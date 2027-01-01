from homeassistant.components.number import NumberDeviceClass, NumberEntity
from homeassistant.const import UnitOfTemperature

from .const import DEFAULT_MAX_TEMP, MIN_TEMP
from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    entities = []
    if coordinator.model.max_temp_key:
        entities.append(MaxTemperature(coordinator, coordinator.model.max_temp_key))
    if coordinator.model.showers:
        entities.append(Showers(coordinator, "reqShw"))
    async_add_entities(entities)


class MaxTemperature(BoilerEntity, NumberEntity):
    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 1

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_translation_key = "medmaxsetpointtemperature"

    @property
    def native_min_value(self):
        return self.settings.get(self._key + "Min") or MIN_TEMP

    @property
    def native_max_value(self):
        return self.settings.get(self._key + "Max") or DEFAULT_MAX_TEMP

    @property
    def native_value(self):
        return self.settings.get(self._key)

    async def async_set_native_value(self, value):
        body = {self._key: {"new": value, "old": self.native_value}}
        await self.coordinator.async_send("plantSettings", body, "settings", self._key, value)


class Showers(BoilerEntity, NumberEntity):
    """Docce richieste (modello Evo, che non ha la temperatura impostabile)."""

    _attr_native_step = 1
    _attr_native_min_value = 0

    @property
    def native_max_value(self):
        return self.data.get("maxReqShw") or 4

    @property
    def native_value(self):
        return self.data.get(self._key)

    async def async_set_native_value(self, value):
        await self.coordinator.async_send(
            "showers", {"new": int(value)}, "data", self._key, int(value))
