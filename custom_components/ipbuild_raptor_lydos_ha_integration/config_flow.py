from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AristonApi, AristonAuthError, AristonError
from .const import CONF_GATEWAY, DOMAIN, SUPPORTED_WHE_TYPES

_LOGGER = logging.getLogger(__name__)


class RaptorBoilerConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._creds: dict = {}
        self._plants: dict[str, str] = {}

    async def _check(self, creds: dict) -> list[dict]:
        api = AristonApi(
            async_get_clientsession(self.hass),
            creds[CONF_USERNAME], creds[CONF_PASSWORD],
        )
        await api.login()
        return await api.get_plants()

    async def _describe(self, creds: dict, velis: list[dict]) -> str:
        """Testo per capire cosa risponde il cloud quando non c'e' nulla di compatibile."""
        plants = velis
        if not plants:
            api = AristonApi(
                async_get_clientsession(self.hass),
                creds[CONF_USERNAME], creds[CONF_PASSWORD],
            )
            try:
                await api.login()
                plants = await api.get_all_plants()
            except AristonError as err:
                return f"velis/plants vuoto, remote/plants errore: {err}"
        source = "velis" if velis else "remote"
        return "; ".join(
            f"[{source}] {p.get('name') or 'senza nome'}: sys {p.get('sys')}, "
            f"wheType {p.get('wheType')}, modello {p.get('wheModelType')}" for p in plants
        ) or "nessun dispositivo"

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                plants = await self._check(user_input)
            except AristonAuthError:
                errors["base"] = "invalid_auth"
            except AristonError:
                errors["base"] = "cannot_connect"
            else:
                self._creds = user_input
                self._plants = {
                    p["gw"]: p.get("name") or p["gw"]
                    for p in plants if p.get("wheType") in SUPPORTED_WHE_TYPES
                }
                if not self._plants:
                    found = await self._describe(user_input, plants)
                    _LOGGER.warning("Nessun dispositivo compatibile. Trovati: %s", found)
                    return self.async_abort(
                        reason="no_devices", description_placeholders={"found": found})
                return await self.async_step_device()
        return self.async_show_form(
            step_id="user", errors=errors,
            data_schema=vol.Schema(
                {vol.Required(CONF_USERNAME): str, vol.Required(CONF_PASSWORD): str}
            ),
        )

    async def async_step_device(self, user_input=None):
        if user_input is not None:
            gw = user_input[CONF_GATEWAY]
            await self.async_set_unique_id(gw)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=self._plants[gw], data={**self._creds, CONF_GATEWAY: gw}
            )
        return self.async_show_form(
            step_id="device",
            data_schema=vol.Schema({vol.Required(CONF_GATEWAY): vol.In(self._plants)}),
        )

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            creds = {CONF_USERNAME: entry.data[CONF_USERNAME], **user_input}
            try:
                await self._check(creds)
            except AristonAuthError:
                errors["base"] = "invalid_auth"
            except AristonError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(entry, data_updates=user_input)
        return self.async_show_form(
            step_id="reauth_confirm", errors=errors,
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): str}),
        )
