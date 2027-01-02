"""The connection from Pulsewire. It connects to Home Assistant, never the other way round.

Both sides prove they know the same code without sending it.
"""

import asyncio
from collections.abc import Callable
import hashlib
import hmac
from http import HTTPStatus
from ipaddress import ip_address
import json
import secrets
from typing import Any

from aiohttp import WSCloseCode, WSMsgType, web
import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_HASS, HomeAssistantView
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError

from .board import Board
from .const import DOMAIN

WRONG_CODE = 4001


class Link:
    """What Pulsewire last said, and the way back to it."""

    def __init__(self, code: str) -> None:
        self.code = code
        self.state: dict[str, Any] = {}
        self.board: Board | None = None
        self._socket: web.WebSocketResponse | None = None
        self._listeners: list[Callable[[], None]] = []
        self._watchers: list[Callable[[str], None]] = []

    @property
    def connected(self) -> bool:
        return self._socket is not None and bool(self.state)

    @callback
    def listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def tell(self) -> None:
        for listener in list(self._listeners):
            listener()

    async def watch(self, watcher: Callable[[str], None]) -> Callable[[], None]:
        """Give watcher the wall's frames. Pulsewire only sends them while someone watches."""
        self._watchers.append(watcher)
        if len(self._watchers) == 1:
            await self._tell_watched()

        @callback
        def stop() -> None:
            self._watchers.remove(watcher)
            if not self._watchers:
                self._telling = asyncio.create_task(self._tell_watched())

        return stop

    async def _tell_watched(self) -> None:
        if self._socket is None or self._socket.closed:
            return
        try:
            await self._socket.send_json({"type": "watch", "on": bool(self._watchers)})
        except ConnectionError:
            pass  # it is told again when Pulsewire is back

    async def set(self, key: str, value: Any) -> None:
        if not self.connected:
            raise HomeAssistantError("Pulsewire is not connected")
        await self._socket.send_json({"type": "set", "key": key, "value": value})

    async def close(self) -> None:
        if self._socket is not None:
            await self._socket.close(code=WSCloseCode.GOING_AWAY)

    def _proof(self, text: str) -> str:
        return hmac.new(self.code.encode(), text.encode(), hashlib.sha256).hexdigest()

    async def _greet(self, socket: web.WebSocketResponse) -> bool:
        async with asyncio.timeout(5):
            hello = await socket.receive_json()
            theirs = str(hello["nonce"])[:128]
            nonce = secrets.token_hex(24)
            await socket.send_json(
                {"type": "challenge", "nonce": nonce, "proof": self._proof(f"ha:{theirs}:{nonce}")}
            )
            auth = await socket.receive_json()
        right = self._proof(f"pulsewire:{nonce}:{theirs}")
        return hmac.compare_digest(str(auth["proof"]).encode(), right.encode())

    async def serve(self, socket: web.WebSocketResponse) -> None:
        try:
            known = await self._greet(socket)
        except (TimeoutError, TypeError, ValueError, KeyError):
            return
        if not known:
            await socket.close(code=WRONG_CODE)
            return
        # a restarted Pulsewire takes over from its old connection
        await self.close()
        self._socket = socket
        self.state = {}
        if self._watchers:
            await self._tell_watched()
        try:
            async for message in socket:
                if message.type is not WSMsgType.TEXT:
                    continue
                try:
                    state = json.loads(message.data)
                except ValueError:
                    break
                if not isinstance(state, dict):
                    continue
                if state.get("type") == "state":
                    self.state = state
                    self.tell()
                elif state.get("type") == "frame" and isinstance(rgb := state.get("rgb"), str):
                    for watcher in list(self._watchers):
                        watcher(rgb)
        finally:
            if self._socket is socket:
                self._socket = None
                self.tell()


@websocket_api.websocket_command({vol.Required("type"): "chromance/subscribe_frames"})
@websocket_api.async_response
async def subscribe_frames(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """What the wall shows, as it changes: base64 of 3 bytes (RGB) per LED.

    For anyone logged in. Not an entity, so nothing of it is recorded.
    """
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Chromance is not set up")
        return

    @callback
    def send(rgb: str) -> None:
        connection.send_message(websocket_api.event_message(msg["id"], {"rgb": rgb}))

    # answered first, so that no frame comes before the answer
    connection.send_result(msg["id"])
    connection.subscriptions[msg["id"]] = await entries[0].runtime_data.watch(send)


class ChromanceView(HomeAssistantView):
    """Where Pulsewire connects to. The code is checked here, not a Home Assistant login."""

    url = "/api/pulsewire/ws"
    name = "api:chromance:ws"
    requires_auth = False

    async def get(self, request: web.Request) -> web.StreamResponse:
        entries = request.app[KEY_HASS].config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            return web.Response(status=HTTPStatus.NOT_FOUND)
        # only straight from the home network: no web page, and nothing passed on by a proxy or
        # tunnel, which would otherwise look like it comes from here
        address = ip_address(request.remote)
        passed_on = any(name in request.headers for name in ("Origin", "X-Forwarded-For", "Cf-Connecting-Ip"))
        if passed_on or not (address.is_private or address.is_loopback):
            return web.Response(status=HTTPStatus.FORBIDDEN)
        socket = web.WebSocketResponse(heartbeat=30, max_msg_size=16384)
        await socket.prepare(request)
        await entries[0].runtime_data.serve(socket)
        return socket
