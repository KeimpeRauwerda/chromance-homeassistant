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
from .entity import ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    add([Wall(entry.runtime_data, entry.entry_id, "wall")])


class Wall(ChromanceEntity, LightEntity):
    _attr_translation_key = "wall"
    _attr_color_mode = ColorMode.BRIGHTNESS
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_supported_features = LightEntityFeature.EFFECT

    @property
    def is_on(self) -> bool | None:
        return self.link.state.get("mode") != "off"

    @property
    def brightness(self) -> int | None:
        return round(self.link.state.get("brightness", 0) * 255)

    @property
    def effect(self) -> str | None:
        return self.link.state.get("effect")

    @property
    def effect_list(self) -> list[str]:
        return self.link.state.get("effects", [])

    async def async_turn_on(self, **kwargs: Any) -> None:
        if ATTR_BRIGHTNESS in kwargs:
            await self.link.set("brightness", kwargs[ATTR_BRIGHTNESS] / 255)
        if ATTR_EFFECT in kwargs:
            await self.link.set("effect", kwargs[ATTR_EFFECT])
        await self.link.set("on", True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.link.set("on", False)
