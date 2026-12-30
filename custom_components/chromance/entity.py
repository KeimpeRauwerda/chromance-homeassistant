"""What all of Chromance's entities share."""

from typing import Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .board import Board, BoardError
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


class BoardToo(ChromanceEntity):
    """What the board can also do itself, when Pulsewire is not connected and a board is set."""

    @property
    def board(self) -> Board | None:
        """The board, if it is the one to talk to now."""
        return None if self.link.connected else self.link.board

    @property
    def state_now(self) -> dict[str, Any]:
        return self.board.state if self.board else self.link.state

    @property
    def available(self) -> bool:
        return self.board.available if self.board else self.link.connected

    async def change(self, changes: dict[str, Any]) -> None:
        if board := self.board:
            try:
                await board.set(changes)
            except BoardError as error:
                raise HomeAssistantError(str(error)) from error
            return
        for key, value in changes.items():
            await self.link.set(key, value)
