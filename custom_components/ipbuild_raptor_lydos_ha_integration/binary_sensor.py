from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        BoilerBinary(entry.runtime_data, key) for key in ("heatReq", "antiLeg"))


class BoilerBinary(BoilerEntity, BinarySensorEntity):
    @property
    def is_on(self):
        value = self.data.get(self._key)
        return None if value is None else bool(value)
