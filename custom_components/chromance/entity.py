"""What all of Chromance's entities share."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .link import Link


class ChromanceEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, link: Link, entry_id: str, key: str) -> None:
        self.link = link
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry_id)}, name="Chromance")

    @property
    def available(self) -> bool:
        return self.link.connected

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.link.listen(self.async_write_ha_state))
