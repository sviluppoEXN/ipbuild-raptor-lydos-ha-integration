from homeassistant.components.water_heater import (
    WaterHeaterEntity, WaterHeaterEntityFeature,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature

from .const import BOOST_WHE_TYPES, DEFAULT_MAX_TEMP, MIN_TEMP, MODES, SET_MAX_TEMP
from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Boiler(entry.runtime_data, "boiler")])


class Boiler(BoilerEntity, WaterHeaterEntity):
    _attr_name = None
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 1
    _attr_min_temp = MIN_TEMP
    _attr_supported_features = (
        WaterHeaterEntityFeature.TARGET_TEMPERATURE
        | WaterHeaterEntityFeature.OPERATION_MODE
        | WaterHeaterEntityFeature.ON_OFF
    )

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        boost = coordinator.whe_type in BOOST_WHE_TYPES
        self._attr_operation_list = [m for m in MODES.values() if boost or m != "boost"]

    @property
    def max_temp(self):
        return self.settings.get(SET_MAX_TEMP) or DEFAULT_MAX_TEMP

    @property
    def current_temperature(self):
        return self.data.get("temp")

    @property
    def target_temperature(self):
        return self.data.get("reqTemp")

    @property
    def current_operation(self):
        return MODES.get(self.data.get("mode"))

    async def _send(self, call, key, value):
        await self.coordinator.async_send(call, "data", key, value)

    async def async_set_temperature(self, **kwargs):
        value = kwargs[ATTR_TEMPERATURE]
        await self._send(
            self.coordinator.api.set_temperature(self.coordinator.gw, value), "reqTemp", value)

    async def async_set_operation_mode(self, operation_mode):
        value = next(k for k, v in MODES.items() if v == operation_mode)
        await self._send(
            self.coordinator.api.set_mode(self.coordinator.gw, value), "mode", value)

    async def async_turn_on(self, **kwargs):
        await self._send(self.coordinator.api.set_power(self.coordinator.gw, True), "on", True)

    async def async_turn_off(self, **kwargs):
        await self._send(self.coordinator.api.set_power(self.coordinator.gw, False), "on", False)
