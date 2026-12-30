"""Music effect, mode and palette."""

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .board import EFFECTS
from .const import DOMAIN
from .entity import BoardToo, ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add([Palette(link, entry.entry_id, "palette")])
    if link.board:
        add([MusicEffect(link, entry.entry_id, "music_effect")])
        # the light and "Follow the music" take its place
        registry = er.async_get(hass)
        if old := registry.async_get_entity_id("select", DOMAIN, f"{entry.entry_id}_mode"):
            registry.async_remove(old)
    else:
        add([Mode(link, entry.entry_id, "mode")])


class MusicEffect(BoardToo, SelectEntity):
    """What shows while music plays. The PC takes it over from the board."""

    _attr_translation_key = "music_effect"
    _attr_options = EFFECTS

    @property
    def current_option(self) -> str | None:
        return self.state_now.get("effect")

    async def async_select_option(self, option: str) -> None:
        await self.change({"effect": option})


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
