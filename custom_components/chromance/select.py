"""The effects and their colouring; without a board, mode and palette."""

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .board import AMBIENT, COLOURINGS, EFFECTS
from .const import DOMAIN
from .entity import BoardToo, ChromanceEntity
from .link import Link


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    registry = er.async_get(hass)
    if link.board:
        add(
            [
                BoardChoice(link, entry.entry_id, "ambient_effect", "ambient", AMBIENT),
                BoardChoice(link, entry.entry_id, "ambient_colours", "ambientColours", COLOURINGS),
                BoardChoice(link, entry.entry_id, "music_effect", "effect", EFFECTS),
                BoardChoice(link, entry.entry_id, "music_colours", "musicColours", COLOURINGS),
            ]
        )
        # the choices above and the switch "Follow the music" take their place
        for key in ("mode", "palette"):
            if old := registry.async_get_entity_id("select", DOMAIN, f"{entry.entry_id}_{key}"):
                registry.async_remove(old)
    else:
        add([Mode(link, entry.entry_id, "mode"), Palette(link, entry.entry_id, "palette")])


class BoardChoice(BoardToo, SelectEntity):
    """A choice the board keeps."""

    def __init__(self, link: Link, entry_id: str, name: str, key: str, options: list[str]) -> None:
        super().__init__(link, entry_id, name)
        self._attr_translation_key = name
        self._attr_options = options
        self._key = key

    @property
    def current_option(self) -> str | None:
        return self.state_now.get(self._key)

    async def async_select_option(self, option: str) -> None:
        await self.change({self._key: option})


class Choice(ChromanceEntity, SelectEntity):
    key: str

    @property
    def current_option(self) -> str | None:
        return self.link.state.get(self.key)

    async def async_select_option(self, option: str) -> None:
        await self.link.set(self.key, option)


class Mode(Choice):
    key = "mode"
    _attr_translation_key = "mode"
    _attr_options = ["automatic", "calm", "off"]


class Palette(Choice):
    key = "palette"
    _attr_translation_key = "palette"

    @property
    def options(self) -> list[str]:
        return self.link.state.get("palettes", [])
