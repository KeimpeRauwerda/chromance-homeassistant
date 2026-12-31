"""What the wall is showing, the tempo, and how much the sound is held back."""

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import ChromanceEntry
from .entity import ChromanceEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ChromanceEntry, add: AddConfigEntryEntitiesCallback
) -> None:
    link = entry.runtime_data
    add(
        [
            Showing(link, entry.entry_id, "showing"),
            Tempo(link, entry.entry_id, "bpm"),
            Buffer(link, entry.entry_id, "buffer"),
        ]
    )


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


class Buffer(ChromanceEntity, SensorEntity):
    """How long Pulsewire holds the sound back. What for, and each light's wait, are attributes."""

    _attr_translation_key = "buffer"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_native_unit_of_measurement = "ms"

    @property
    def native_value(self) -> int | None:
        return (self.link.state.get("buffer") or {}).get("held")

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        buffer = self.link.state.get("buffer")
        if not buffer:
            return None
        return {key: buffer.get(key) for key in ("ahead", "sync", "early", "spare", "lights")}
