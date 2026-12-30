"""Follow the music, and Kick mode."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import BoardToo


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add([KickMode(link, entry.entry_id, "kick_mode")])
    if link.board:
        add([Follow(link, entry.entry_id, "follow")])


class Follow(BoardToo, SwitchEntity):
    """On: the music effect while music plays. Off: the wall stays on its calm effect."""

    _attr_translation_key = "follow"

    @property
    def is_on(self) -> bool | None:
        return self.state_now.get("follow")

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.change({"follow": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.change({"follow": False})


class KickMode(BoardToo, SwitchEntity):
    _attr_translation_key = "kick_mode"

    @property
    def is_on(self) -> bool | None:
        return self.state_now.get("kickMode")

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)

    async def _set(self, on: bool) -> None:
        await self.change({"kickMode": on})
        # the PC draws with its own
        if self.board and self.link.connected:
            await self.link.set("kickMode", on)
