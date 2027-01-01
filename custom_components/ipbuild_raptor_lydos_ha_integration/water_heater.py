from homeassistant.components.water_heater import (
    WaterHeaterEntity, WaterHeaterEntityFeature,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError

from .const import DEFAULT_MAX_TEMP, MIN_TEMP
from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Boiler(entry.runtime_data, "boiler")])


class Boiler(BoilerEntity, WaterHeaterEntity):
    _attr_name = None
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 1
    _attr_min_temp = MIN_TEMP

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._model = coordinator.model
        features = (WaterHeaterEntityFeature.OPERATION_MODE
                    | WaterHeaterEntityFeature.ON_OFF)
        if self._model.target:
            features |= WaterHeaterEntityFeature.TARGET_TEMPERATURE
        self._attr_supported_features = features
        self._attr_operation_list = list(self._model.modes.values())

    @property
    def max_temp(self):
        return self.settings.get(self._model.max_temp_key) or DEFAULT_MAX_TEMP

    @property
    def current_temperature(self):
        return self.data.get(self._model.current)

    @property
    def target_temperature(self):
        return self.data.get(self._model.target) if self._model.target else None

    @property
    def current_operation(self):
        value = self.data.get(self._model.mode_key)
        if self.coordinator.whe_type == 2 and value == 8:  # boost permanente
            return "boost"
        return self._model.modes.get(value)

    async def async_set_temperature(self, **kwargs):
        value = kwargs[ATTR_TEMPERATURE]
        if self._model.path == "slpPlantData":
            reduced = self.data.get("reducedTemp") or 0
            action, body = "temperatures", {
                "new": {"comfort": value, "reduced": reduced},
                "old": {"comfort": self.target_temperature, "reduced": reduced}}
        else:
            action, body = "temperature", {"new": value}
        await self.coordinator.async_send(action, body, "data", self._model.target, value)

    async def async_set_operation_mode(self, operation_mode):
        value = next(k for k, v in self._model.modes.items() if v == operation_mode)
        # il Nuos usa un percorso diverso, e GREEN (0) viene ignorato dall'API
        if self._model.path == "slpPlantData":
            if value == 0:
                raise HomeAssistantError("Modalita' Green impostabile solo dall'app Ariston")
            action = "operativeMode"
        else:
            action = "mode"
        await self.coordinator.async_send(
            action, {"new": value}, "data", self._model.mode_key, value)

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_send("switch", True, "data", "on", True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_send("switch", False, "data", "on", False)
