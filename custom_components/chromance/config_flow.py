"""Setting up asks for the code that the Chromance app shows, and nothing else."""

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_CODE, DOMAIN

SCHEMA = vol.Schema({vol.Required(CONF_CODE): str})


class ChromanceConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add Chromance, or give it a new code."""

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
