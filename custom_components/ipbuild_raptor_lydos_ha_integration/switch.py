from homeassistant.components.switch import SwitchEntity

from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    model = coordinator.model
    entities = []
    if model.eco:
        entities.append(DataSwitch(coordinator, "eco", "eco", "switchEco"))
    if model.boost_switch:
        entities.append(DataSwitch(coordinator, "boost", "boostOn", "boost"))
    if model.antileg_key:
        entities.append(AntiLegSwitch(coordinator, model.antileg_key))
    async_add_entities(entities)


class DataSwitch(BoilerEntity, SwitchEntity):
    def __init__(self, coordinator, key, field, action):
        super().__init__(coordinator, key)
        self._field = field
        self._action = action

    @property
    def is_on(self):
        return self.data.get(self._field)

    async def _set(self, value):
        # switchEco esiste solo sotto medPlantData, anche per il modello Evo
        if self._action == "switchEco" and self.coordinator.model.path == "plantData":
            await self.coordinator.api.post("medPlantData", self.coordinator.gw, self._action, value)
            await self.coordinator.async_request_refresh()
            return
        await self.coordinator.async_send(self._action, value, "data", self._field, value)

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)


class AntiLegSwitch(BoilerEntity, SwitchEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_translation_key = "medantilegionellaonoff"  # stesso nome per tutti

    @property
    def is_on(self):
        value = self.settings.get(self._key)
        return None if value is None else bool(value)

    async def _set(self, value):
        body = {self._key: {"new": float(value), "old": float(bool(self.is_on))}}
        await self.coordinator.async_send(
            "plantSettings", body, "settings", self._key, float(value))

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)
