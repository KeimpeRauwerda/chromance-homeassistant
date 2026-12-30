"""Kick mode."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([KickMode(entry.runtime_data, entry.entry_id, "kick_mode")])


class KickMode(ChromanceEntity, SwitchEntity):
    _attr_translation_key = "kick_mode"

    @property
    def is_on(self) -> bool | None:
        return self.link.state.get("kickMode")

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.link.set("kickMode", True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.link.set("kickMode", False)
