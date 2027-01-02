"""Chromance: the LED wall, which Pulsewire on a PC at home makes follow the music."""

import asyncio
from datetime import timedelta
import logging
from pathlib import Path

from homeassistant.components import websocket_api
from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_PLAYING, STATE_UNAVAILABLE, STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_interval
from homeassistant.loader import async_get_integration

from .board import Board, BoardError
from .const import CONF_BOARD, CONF_CODE, CONF_PASSWORD, CONF_SPOTIFY, DOMAIN
from .link import Link, ChromanceView, subscribe_frames

PLATFORMS = [Platform.LIGHT, Platform.NUMBER, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]
BOARD_EVERY = 3  # seconds
SPOTIFY_EVERY = timedelta(seconds=30)
_LOGGER = logging.getLogger(__name__)

type ChromanceEntry = ConfigEntry[Link]


async def async_setup_entry(hass: HomeAssistant, entry: ChromanceEntry) -> bool:
    """Wait for Pulsewire to connect, and watch the board meanwhile if one is set."""
    link = entry.runtime_data = Link(entry.data[CONF_CODE])
    if address := entry.options.get(CONF_BOARD):
        link.board = Board(
            async_get_clientsession(hass), address, entry.options.get(CONF_PASSWORD, ""), link.tell
        )
    # a view cannot be taken away again, so it is added once
    if DOMAIN not in hass.data:
        hass.data[DOMAIN] = True
        hass.http.register_view(ChromanceView())
        websocket_api.async_register_command(hass, subscribe_frames)
        await _offer_card(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if link.board:
        entry.async_create_background_task(hass, _watch(link), "chromance board")
        if player := entry.options.get(CONF_SPOTIFY):
            _tell_spotify(hass, entry, player)
    return True


async def _offer_card(hass: HomeAssistant) -> None:
    """The dashboard card (type custom:chromance-card): static files that hold nothing private."""
    folder = str(Path(__file__).parent / "card")
    await hass.http.async_register_static_paths([StaticPathConfig("/chromance_card", folder, False)])
    if "frontend" in hass.config.components:
        version = (await async_get_integration(hass, DOMAIN)).version
        add_extra_js_url(hass, f"/chromance_card/chromance-card.js?v={version}")


async def _watch(link: Link) -> None:
    """Ask the board how it is."""
    while True:
        await link.board.refresh()
        await asyncio.sleep(BOARD_EVERY)


def _tell_spotify(hass: HomeAssistant, entry: ChromanceEntry, player: str) -> None:
    """Tell the board whether Spotify plays, on a change and every half minute (it forgets after 90 s)."""

    async def tell(*_: object) -> None:
        state = hass.states.get(player)
        # not knowing is not the same as not playing: then the board's microphone decides alone
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return
        try:
            await entry.runtime_data.board.set({"spotify": state.state == STATE_PLAYING})
        except BoardError as error:
            _LOGGER.debug("Spotify's state did not reach the board: %s", error)

    entry.async_on_unload(async_track_state_change_event(hass, [player], tell))
    entry.async_on_unload(async_track_time_interval(hass, tell, SPOTIFY_EVERY))
    entry.async_create_background_task(hass, tell(), "chromance spotify")


async def async_unload_entry(hass: HomeAssistant, entry: ChromanceEntry) -> bool:
    """Disconnect."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.close()
    return unloaded
