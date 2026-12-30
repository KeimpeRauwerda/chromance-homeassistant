"""Mode and palette."""

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add([Mode(link, entry.entry_id, "mode"), Palette(link, entry.entry_id, "palette")])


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
