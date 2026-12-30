"""The wall as a light: on, brightness and effect."""

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .board import AMBIENT
from .entity import BoardToo


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([Wall(entry.runtime_data, entry.entry_id, "wall")])


class Wall(BoardToo, LightEntity):
    _attr_translation_key = "wall"
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_supported_features = LightEntityFeature.EFFECT

    @property
    def is_on(self) -> bool | None:
        if self.board:
            return self.state_now.get("on")
        return self.state_now.get("mode") != "off"

    @property
    def brightness(self) -> int | None:
        level = self.state_now.get("brightness")
        return None if level is None else round(level * 255)

    # with a board: what shows without music; without one: Pulsewire's effect
    @property
    def effect(self) -> str | None:
        return self.state_now.get("ambient" if self.board else "effect")

    @property
    def effect_list(self) -> list[str]:
        return AMBIENT if self.board else self.state_now.get("effects", [])

    async def async_turn_on(self, **kwargs: Any) -> None:
        changes: dict[str, Any] = {}
        if ATTR_BRIGHTNESS in kwargs:
            changes["brightness"] = kwargs[ATTR_BRIGHTNESS] / 255
        if ATTR_EFFECT in kwargs:
            changes["ambient" if self.board else "effect"] = kwargs[ATTR_EFFECT]
        changes["on"] = True
        await self.change(changes)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.change({"on": False})
