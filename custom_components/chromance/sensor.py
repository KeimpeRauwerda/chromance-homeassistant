"""What the wall is showing, and the tempo."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add([Showing(link, entry.entry_id, "showing"), Tempo(link, entry.entry_id, "bpm")])


class Showing(ChromanceEntity, SensorEntity):
    _attr_translation_key = "showing"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["music", "calm", "off"]

    @property
    def native_value(self) -> str | None:
        return self.link.state.get("showing")


class Tempo(ChromanceEntity, SensorEntity):
    _attr_translation_key = "bpm"
    _attr_native_unit_of_measurement = "BPM"
    _attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def native_value(self) -> int | None:
        return self.link.state.get("bpm") or None
