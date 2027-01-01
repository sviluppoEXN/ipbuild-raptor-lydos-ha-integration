from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import AristonApi, AristonAuthError, AristonError
from .const import CONF_GATEWAY, DOMAIN, ENERGY_SCAN_MINUTES, DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class BoilerCoordinator(DataUpdateCoordinator[dict]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: AristonApi) -> None:
        super().__init__(
            hass, _LOGGER, name=DOMAIN, config_entry=entry,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.api = api
        self.gw: str = entry.data[CONF_GATEWAY]

    async def _async_update_data(self) -> dict:
        try:
            return {
                "data": await self.api.get_data(self.gw),
                "settings": await self.api.get_settings(self.gw),
            }
        except AristonAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except AristonError as err:
            raise UpdateFailed(str(err)) from err

    async def async_send(self, call, section: str, key: str, value) -> None:
        """Invia un comando e aggiorna subito lo stato locale (il cloud è lento)."""
        try:
            await call
        except AristonError as err:
            raise HomeAssistantError(str(err)) from err
        self.async_set_updated_data(
            {**self.data, section: {**self.data[section], key: value}}
        )


class EnergyCoordinator(DataUpdateCoordinator[list]):
    """Consumi: letti più di rado e separati, così un errore non blocca il resto."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: AristonApi,
                 model_type: int) -> None:
        super().__init__(
            hass, _LOGGER, name=f"{DOMAIN}_energy", config_entry=entry,
            update_interval=timedelta(minutes=ENERGY_SCAN_MINUTES),
        )
        self.api = api
        self.gw: str = entry.data[CONF_GATEWAY]
        self.model_type = model_type

    async def _async_update_data(self) -> list:
        try:
            return await self.api.get_consumptions(self.gw)
        except AristonError as err:
            raise UpdateFailed(str(err)) from err
