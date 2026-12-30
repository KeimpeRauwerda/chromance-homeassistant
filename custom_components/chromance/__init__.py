"""Chromance: the LED wall, which Pulsewire on a PC at home makes follow the music."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .const import CONF_CODE, DOMAIN
from .link import Link, ChromanceView

PLATFORMS = [Platform.LIGHT, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]

type ChromanceEntry = ConfigEntry[Link]


async def async_setup_entry(hass: HomeAssistant, entry: ChromanceEntry) -> bool:
    """Wait for Pulsewire to connect."""
    entry.runtime_data = Link(entry.data[CONF_CODE])
    # a view cannot be taken away again, so it is added once
    if DOMAIN not in hass.data:
        hass.data[DOMAIN] = True
        hass.http.register_view(ChromanceView())
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ChromanceEntry) -> bool:
    """Disconnect."""
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.close()
    return unloaded
