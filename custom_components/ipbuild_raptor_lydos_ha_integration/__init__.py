from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AristonApi, AristonAuthError, AristonError
from .const import CONF_GATEWAY, SUPPORTED_WHE_TYPES
from .coordinator import BoilerCoordinator, EnergyCoordinator

PLATFORMS = [
    Platform.WATER_HEATER, Platform.SENSOR, Platform.BINARY_SENSOR,
    Platform.SWITCH, Platform.NUMBER,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    api = AristonApi(
        async_get_clientsession(hass),
        entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD],
    )
    try:
        await api.login()
    except AristonAuthError as err:
        raise ConfigEntryAuthFailed(str(err)) from err
    except AristonError as err:
        raise ConfigEntryNotReady(str(err)) from err

    try:
        plants = await api.get_plants()
    except AristonError as err:
        raise ConfigEntryNotReady(str(err)) from err
    plant = next((p for p in plants if p["gw"] == entry.data[CONF_GATEWAY]), {})
    whe_type = plant.get("wheType")
    if whe_type not in SUPPORTED_WHE_TYPES:
        raise ConfigEntryNotReady(f"Scaldabagno non trovato o non supportato: wheType {whe_type}")
    coordinator = BoilerCoordinator(hass, entry, api, whe_type)
    await coordinator.async_config_entry_first_refresh()
    model_type = (coordinator.whe_type, plant.get("wheModelType"))
    coordinator.energy = EnergyCoordinator(hass, entry, api, model_type)
    await coordinator.energy.async_refresh()  # non blocca l'avvio se fallisce
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
