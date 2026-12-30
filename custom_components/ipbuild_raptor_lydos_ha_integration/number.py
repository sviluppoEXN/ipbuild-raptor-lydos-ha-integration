from homeassistant.components.number import NumberDeviceClass, NumberEntity
from homeassistant.const import UnitOfTemperature

from .const import DEFAULT_MAX_TEMP, MIN_TEMP, SET_MAX_TEMP
from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([MaxTemperature(entry.runtime_data, SET_MAX_TEMP)])


class MaxTemperature(BoilerEntity, NumberEntity):
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 1

    @property
    def native_min_value(self):
        return self.settings.get(SET_MAX_TEMP + "Min") or MIN_TEMP

    @property
    def native_max_value(self):
        return self.settings.get(SET_MAX_TEMP + "Max") or DEFAULT_MAX_TEMP

    @property
    def native_value(self):
        return self.settings.get(SET_MAX_TEMP)

    async def async_set_native_value(self, value):
        await self.coordinator.async_send(
            self.coordinator.api.set_setting(
                self.coordinator.gw, SET_MAX_TEMP, value, self.native_value),
            "settings", SET_MAX_TEMP, value)
