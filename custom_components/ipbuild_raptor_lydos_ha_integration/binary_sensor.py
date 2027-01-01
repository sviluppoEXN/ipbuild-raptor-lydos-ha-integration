from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import BoilerEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        BoilerBinary(entry.runtime_data, key) for key in entry.runtime_data.model.binary)


class BoilerBinary(BoilerEntity, BinarySensorEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        if key == "state":  # il modello Evo chiama cosi' "in riscaldamento"
            self._attr_translation_key = "heatreq"

    @property
    def is_on(self):
        value = self.data.get(self._key)
        return None if value is None else bool(value)
