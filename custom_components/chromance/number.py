"""How strongly the board on its own reacts to its microphone."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import BoardToo


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([Sensitivity(entry.runtime_data, entry.entry_id, "sensitivity")])


class Sensitivity(BoardToo, NumberEntity):
    """Only the board has it, so it is there while the board is the one to talk to."""

    _attr_translation_key = "sensitivity"
    _attr_native_min_value = 0.5
    _attr_native_max_value = 3
    _attr_native_step = 0.1
    _attr_mode = NumberMode.SLIDER

    @property
    def available(self) -> bool:
        return bool(self.board and "sensitivity" in self.board.state)

    @property
    def native_value(self) -> float | None:
        return self.state_now.get("sensitivity")

    async def async_set_native_value(self, value: float) -> None:
        await self.change({"sensitivity": value})
