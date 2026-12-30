"""Kick mode."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import BoardToo


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([KickMode(entry.runtime_data, entry.entry_id, "kick_mode")])


class KickMode(BoardToo, SwitchEntity):
    _attr_translation_key = "kick_mode"

    @property
    def is_on(self) -> bool | None:
        return self.state_now.get("kickMode")

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.change({"kickMode": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.change({"kickMode": False})
