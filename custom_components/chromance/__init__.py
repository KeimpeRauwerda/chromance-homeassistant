"""Chromance: the LED wall, which Pulsewire on a PC at home makes follow the music."""

import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .board import Board
from .const import CONF_BOARD, CONF_CODE, CONF_PASSWORD, DOMAIN
from .link import Link, ChromanceView

PLATFORMS = [Platform.LIGHT, Platform.NUMBER, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]
BOARD_EVERY = 5  # seconds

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
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    if link.board:
        entry.async_create_background_task(hass, _watch(link), "chromance board")
    return True


async def _watch(link: Link) -> None:
    """Ask the board how it is, but only while Pulsewire is not there to say."""
    while True:
        if link.connected:
            link.board.forget()
        else:
            await link.board.refresh()
        await asyncio.sleep(BOARD_EVERY)


async def async_unload_entry(hass: HomeAssistant, entry: ChromanceEntry) -> bool:
    """Disconnect."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.close()
    return unloaded
