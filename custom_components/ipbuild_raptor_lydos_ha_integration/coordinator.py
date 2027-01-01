from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AristonApi, AristonAuthError, AristonError
from .models import MODELS, Model
from .const import CONF_GATEWAY, DOMAIN, SCAN_INTERVAL_SECONDS

_LOGGER = logging.getLogger(__name__)


class BoilerCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: AristonApi,
                 whe_type: int) -> None:
        super().__init__(
            hass, _LOGGER, name=DOMAIN, config_entry=entry,
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )
        self.api = api
        self.gw: str = entry.data[CONF_GATEWAY]
        self.whe_type = whe_type
        self.model: Model = MODELS[whe_type]

    async def _async_update_data(self) -> dict:
        try:
            return {
                "data": await self.api.get_data(self.model.path, self.gw),
                # il modello senza prefisso (Evo) non ha impostazioni note
                "settings": await self.api.get_settings(self.model.path, self.gw)
                if self.model.prefix else {},
            }
        except AristonAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except AristonError as err:
            raise UpdateFailed(str(err)) from err

    async def async_send(self, action: str, body, section: str, key: str, value) -> None:
        """Invia un comando e aggiorna subito lo stato locale (il cloud è lento)."""
        try:
            await self.api.post(self.model.path, self.gw, action, body)
        except AristonError as err:
            raise HomeAssistantError(str(err)) from err
        self.async_set_updated_data(
            {**self.data, section: {**self.data[section], key: value}}
        )


class EnergyCoordinator(DataUpdateCoordinator[list]):
    """Consumi: letti più di rado e separati, così un errore non blocca il resto."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: AristonApi,
                 model_type: tuple) -> None:
        super().__init__(
            hass, _LOGGER, name=f"{DOMAIN}_energy", config_entry=entry,
            update_interval=timedelta(minutes=30),
        )
        self.api = api
        self.gw: str = entry.data[CONF_GATEWAY]
        self.model_type = model_type

    async def _async_update_data(self) -> list:
        try:
            return await self.api.get_consumptions(self.gw, MODELS[self.model_type[0]].usages)
        except AristonError as err:
            raise UpdateFailed(str(err)) from err
