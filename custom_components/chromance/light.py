"""The wall as a light, and the colour of the music effect."""

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .board import AMBIENT, ITS_OWN, ONE_COLOUR
from .entity import BoardToo


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add([Wall(link, entry.entry_id, "wall")])
    if link.board:
        add([MusicColour(link, entry.entry_id, "music_colour")])


class Wall(BoardToo, LightEntity):
    _attr_translation_key = "wall"
    _attr_supported_features = LightEntityFeature.EFFECT

    # with a board it also has a colour: the one the ambient effect gets
    @property
    def color_mode(self) -> ColorMode:
        return ColorMode.RGB if self.link.board else ColorMode.BRIGHTNESS

    @property
    def supported_color_modes(self) -> set[ColorMode]:
        return {self.color_mode}

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        return self.state_now.get("ambientColour") if self.link.board else None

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
        if ATTR_RGB_COLOR in kwargs:
            changes["ambientColours"] = kwargs[ATTR_RGB_COLOR]
            # warm white has no other colour: a picked one then means a plain colour
            if ATTR_EFFECT not in kwargs and self.state_now.get("ambient") == "Warm white":
                changes["ambient"] = "Solid"
        changes["on"] = True
        await self.change(changes)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.change({"on": False})


class MusicColour(BoardToo, LightEntity):
    """The one colour of the music effect. Off: the effect has its own colours or a palette."""

    _attr_translation_key = "music_colour"
    _attr_color_mode = ColorMode.RGB
    _attr_supported_color_modes = {ColorMode.RGB}
    _attr_icon = "mdi:palette"

    @property
    def is_on(self) -> bool | None:
        colouring = self.state_now.get("musicColours")
        return None if colouring is None else colouring == ONE_COLOUR

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        return self.state_now.get("musicColour")

    @property
    def brightness(self) -> int:
        return 255

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.change({"musicColours": kwargs.get(ATTR_RGB_COLOR, ONE_COLOUR)})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.change({"musicColours": ITS_OWN})
