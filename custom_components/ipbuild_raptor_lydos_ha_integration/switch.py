from homeassistant.components.switch import SwitchEntity

from .const import SET_ANTILEG
from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities(
        [EcoSwitch(coordinator, "eco"), AntiLegSwitch(coordinator, SET_ANTILEG)])


class EcoSwitch(BoilerEntity, SwitchEntity):
    @property
    def is_on(self):
        return self.data.get("eco")

    async def _set(self, value):
        await self.coordinator.async_send(
            self.coordinator.api.set_eco(self.coordinator.gw, value), "data", "eco", value)

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)


class AntiLegSwitch(BoilerEntity, SwitchEntity):
    @property
    def is_on(self):
        value = self.settings.get(self._key)
        return None if value is None else bool(value)

    async def _set(self, value):
        await self.coordinator.async_send(
            self.coordinator.api.set_setting(
                self.coordinator.gw, self._key, float(value), float(bool(self.is_on))),
            "settings", self._key, float(value))

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)
