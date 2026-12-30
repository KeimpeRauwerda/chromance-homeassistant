"""Setting up asks for the code that the Chromance app shows, and nothing else.

The options can add the board's address and password, and which media player is Spotify.
"""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlowWithReload
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .board import address_of
from .const import CONF_BOARD, CONF_CODE, CONF_PASSWORD, CONF_SPOTIFY, DOMAIN

SCHEMA = vol.Schema({vol.Required(CONF_CODE): str})


class ChromanceConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add Chromance, or give it a new code."""

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> "ChromanceOptionsFlow":
        return ChromanceOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            code = user_input[CONF_CODE].strip()
            if len(code) >= 16:
                return self.async_create_entry(title="Chromance", data={CONF_CODE: code})
            errors[CONF_CODE] = "too_short"
        return self.async_show_form(step_id="user", data_schema=SCHEMA, errors=errors)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            code = user_input[CONF_CODE].strip()
            if len(code) >= 16:
                return self.async_update_reload_and_abort(self._get_reconfigure_entry(), data={CONF_CODE: code})
            errors[CONF_CODE] = "too_short"
        return self.async_show_form(step_id="reconfigure", data_schema=SCHEMA, errors=errors)


class ChromanceOptionsFlow(OptionsFlowWithReload):
    """The board's address and password. An empty address takes both away."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors = {}
        saved = self.config_entry.options
        address = saved.get(CONF_BOARD, "")
        if user_input is not None:
            typed = user_input.get(CONF_BOARD, "").strip()
            if not typed:
                return self.async_create_entry(data={})
            try:
                address = address_of(typed)
            except ValueError:
                address = typed
                errors[CONF_BOARD] = "bad_address"
            else:
                # left empty it stays, but never moves on to another address by itself
                password = user_input.get(CONF_PASSWORD) or (
                    saved.get(CONF_PASSWORD) if address == saved.get(CONF_BOARD) else None
                )
                if password:
                    data = {CONF_BOARD: address, CONF_PASSWORD: password}
                    if player := user_input.get(CONF_SPOTIFY):
                        data[CONF_SPOTIFY] = player
                    return self.async_create_entry(data=data)
                errors[CONF_PASSWORD] = "password_needed"
        # the password is never sent back to the page
        schema = vol.Schema(
            {
                vol.Optional(CONF_BOARD, description={"suggested_value": address}): str,
                vol.Optional(CONF_PASSWORD): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
                vol.Optional(CONF_SPOTIFY, description={"suggested_value": saved.get(CONF_SPOTIFY)}): EntitySelector(
                    EntitySelectorConfig(domain="media_player")
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
