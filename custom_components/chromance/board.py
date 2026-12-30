"""The board itself, running the Chromance firmware. It keeps the wall's controls, with or without the PC.

Nothing from Home Assistant in here, so it can be tried against a stand-in board on its own.
"""

import asyncio
from base64 import b64encode
from collections.abc import Callable
import json
from typing import Any

import aiohttp
from yarl import URL

# the firmware's lists: the board does not give them itself
EFFECTS = ["Bloom", "Sound pulse", "Sound spectrum", "Zones"]  # sound reactive, for music
AMBIENT = [  # without music
    "Warm white", "Solid", "Breathe", "Drift", "Sparkle", "Aurora", "Embers", "Fireworks", "Plasma", "Ripples", "Bar flow"
]
# the firmware's palettes, in its order
PALETTES = [
    "Sunset", "Splash", "Breeze", "Departure", "Fire", "Icefire", "Light Pink", "Autumn", "Magred",
    "Yelmag", "Yelblu", "Party", "Atlantica", "April Night", "Aurora", "Sakura", "Tiamat", "C9",
]
# how an effect is coloured
ITS_OWN, ONE_COLOUR = "Its own", "One colour"
COLOURINGS = [ITS_OWN, ONE_COLOUR, *PALETTES]
USER = "chromance"
TIMEOUT = aiohttp.ClientTimeout(total=5)
MISSES = 2  # unanswered in a row before the board counts as gone: it has one thing to do at a time
LONGEST = 4096  # bytes; its answers are a few hundred


class BoardError(Exception):
    """The board could not be told."""


class NotChromance(BoardError):
    """Something answers at that address, but not this firmware (WLED, say)."""


def address_of(text: str) -> str:
    """The host, with a port if one was given, of what was typed. ValueError if it is not that."""
    text = text.strip()
    if "://" not in text:
        text = f"http://{text}"
    url = URL(text)
    extra = url.user or url.password or url.query_string or url.fragment or url.path not in ("", "/")
    if url.scheme != "http" or not url.host or extra or any(c.isspace() for c in url.host):
        raise ValueError("not an address")
    host = f"[{url.host}]" if ":" in url.host else url.host
    return host if url.is_default_port() else f"{host}:{url.port}"


def rgb_of(text: Any) -> tuple[int, int, int] | None:
    """The three numbers of "#rrggbb", or None."""
    if not isinstance(text, str) or len(text) != 7 or text[0] != "#":
        return None
    try:
        value = int(text[1:], 16)
    except ValueError:
        return None
    return value >> 16, value >> 8 & 255, value & 255


def colouring_of(said: Any) -> str | None:
    """The name of a colouring as the board says it: "own", "#rrggbb" or "p<number>"."""
    if said == "own":
        return ITS_OWN
    if rgb_of(said) is not None:
        return ONE_COLOUR
    if isinstance(said, str) and said[:1] == "p" and said[1:].isdigit() and int(said[1:]) < len(PALETTES):
        return PALETTES[int(said[1:])]
    return None


def colouring_for_board(value: Any) -> str:
    """A colouring's name, or the three numbers of one colour."""
    if isinstance(value, (tuple, list)):
        return "#" + "".join(f"{min(max(int(v), 0), 255):02x}" for v in value)
    if value == ITS_OWN:
        return "own"
    if value == ONE_COLOUR:
        return "colour"  # the one it kept
    if value in PALETTES:
        return f"p{PALETTES.index(value)}"
    raise BoardError(f"The board has no colouring {value}")


class Board:
    """What the board last said, in the shape of Pulsewire's state, and the way to change it."""

    def __init__(
        self, session: aiohttp.ClientSession, address: str, password: str, tell: Callable[[], None]
    ) -> None:
        self.state: dict[str, Any] = {}
        self._session = session
        self._url = f"http://{address}"
        self._auth = {"Authorization": "Basic " + b64encode(f"{USER}:{password}".encode()).decode()}
        self._tell = tell
        self._misses = 0
        self._busy = asyncio.Lock()  # one request at a time, and no old answer over a new one

    @property
    def available(self) -> bool:
        return bool(self.state)

    def _take(self, state: dict[str, Any]) -> None:
        if state != self.state:
            self.state = state
            self._tell()

    def forget(self) -> None:
        """What it said last is not to be shown any longer."""
        self._misses = 0
        self._take({})

    async def _ask(self, method: str, path: str, **how: Any) -> dict[str, Any]:
        # no redirects: the password goes to this address and nowhere else
        async with self._session.request(
            method, self._url + path, timeout=TIMEOUT, allow_redirects=False, **how
        ) as response:
            if response.status == 401:
                raise BoardError("The board refuses the password")
            if response.status != 200:
                raise BoardError(f"The board answers {response.status}")
            body = b""
            async for chunk in response.content.iter_chunked(LONGEST):
                body += chunk
                if len(body) > LONGEST:
                    raise NotChromance("That is not the Chromance firmware")
        try:
            answer = json.loads(body)
        except ValueError:
            answer = None
        if not isinstance(answer, dict):
            raise NotChromance("That is not the Chromance firmware")
        return answer

    async def _check(self) -> None:
        if (await self._ask("GET", "/")).get("firmware") != "chromance":
            raise NotChromance("That is not the Chromance firmware")

    @staticmethod
    def _read(own: dict[str, Any]) -> dict[str, Any]:
        state = {
            "on": bool(own.get("on")),
            "effect": own.get("effect"),
            "ambient": own.get("ambient"),
            "kickMode": bool(own.get("kick")),
        }
        if isinstance(own.get("follow"), bool):
            state["follow"] = own["follow"]
        if isinstance(own.get("detect"), bool):
            state["detect"] = own["detect"]
        brightness = own.get("brightness")
        if isinstance(brightness, (int, float)):
            state["brightness"] = min(max(brightness, 0), 1)
        if isinstance(own.get("sensitivity"), (int, float)):
            state["sensitivity"] = round(own["sensitivity"], 2)
        for which in ("music", "ambient"):
            if (name := colouring_of(own.get(f"{which}Colours"))) is not None:
                state[f"{which}Colours"] = name
            if (colour := rgb_of(own.get(f"{which}Colour"))) is not None:
                state[f"{which}Colour"] = colour
        return state

    async def refresh(self) -> None:
        """Ask how it is. Never raises for a board that is away or is something else."""
        async with self._busy:
            try:
                await self._check()
                own = await self._ask("GET", "/own")
            except NotChromance:
                self.forget()
            except (BoardError, aiohttp.ClientError, TimeoutError, OSError, ValueError):
                self._misses += 1
                if self._misses >= MISSES:
                    self._take({})
            else:
                self._misses = 0
                self._take(self._read(own))

    async def set(self, changes: dict[str, Any]) -> None:
        """Change on, follow, spotify, brightness (0..1), effect, ambient, their colouring, kickMode, sensitivity."""
        form = {}
        for key, value in changes.items():
            if key in ("on", "follow", "detect", "spotify"):
                form[key] = "1" if value else "0"
            elif key == "kickMode":
                form["kick"] = "1" if value else "0"
            elif key == "brightness":
                form["brightness"] = f"{min(max(value, 0), 1):.3f}"
            elif key == "sensitivity":
                form["sensitivity"] = f"{min(max(value, 0.5), 3):.2f}"
            elif key in ("effect", "ambient"):
                form[key] = str(value)
            elif key in ("musicColours", "ambientColours"):
                form[key] = colouring_for_board(value)
            else:
                raise BoardError(f"The board has no {key}")
        async with self._busy:
            try:
                await self._check()  # before the password goes there
                own = await self._ask("POST", "/own", data=form, headers=self._auth)
            except (aiohttp.ClientError, TimeoutError, OSError, ValueError) as error:
                raise BoardError("The board does not answer") from error
            self._misses = 0
            self._take(self._read(own))
