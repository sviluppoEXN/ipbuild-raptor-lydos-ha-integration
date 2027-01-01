from datetime import datetime

from homeassistant.components.sensor import (
    RestoreSensor, SensorDeviceClass, SensorEntity, SensorStateClass,
)
from homeassistant.const import UnitOfEnergy, UnitOfTemperature, UnitOfTime
from homeassistant.core import callback
from homeassistant.helpers.restore_state import RestoredExtraData
from homeassistant.util import dt as dt_util

from . import energy
from .entity import BoilerEntity

# chiave API, device class, unità
SENSORS = (
    ("temp", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("procReqTemp", SensorDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS),
    ("avShw", None, None),
    ("rmTm", SensorDeviceClass.DURATION, UnitOfTime.MINUTES),
)

PERIODS = (
    ("energy_day", energy.DAY), ("energy_week", energy.WEEK),
    ("energy_month", energy.MONTH), ("energy_year", energy.YEAR),
)


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    async_add_entities(BoilerSensor(coordinator, *s) for s in SENSORS
                       if s[0] in coordinator.data["data"])
    async_add_entities(
        PeriodEnergy(coordinator.energy, key, period) for key, period in PERIODS)
    async_add_entities([TotalEnergy(coordinator.energy, "energy_total")])


class BoilerSensor(BoilerEntity, SensorEntity):
    def __init__(self, coordinator, key, device_class, unit):
        super().__init__(coordinator, key)
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self):
        value = self.data.get(self._key)
        if self._key == "rmTm" and value:  # "HH:MM:SS" -> minuti
            hours, minutes, _ = value.split(":")
            return int(hours) * 60 + int(minutes)
        return value


class PeriodEnergy(BoilerEntity, SensorEntity):
    """Somma mobile del periodo (ultime 24 ore, ultima settimana, ...)."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    def __init__(self, coordinator, key, period):
        super().__init__(coordinator, key)
        self._period = period

    @property
    def native_value(self):
        return energy.total(self.coordinator.data or [], self._period)


class TotalEnergy(BoilerEntity, RestoreSensor):
    """Contatore progressivo per la dashboard Energia."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._total = 0.0
        self._last: datetime | None = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        if stored := await self.async_get_last_extra_data():
            saved = stored.as_dict()
            self._total = saved.get("total", 0.0)
            if saved.get("last"):
                self._last = datetime.fromisoformat(saved["last"])
        self._count()

    @property
    def extra_restore_state_data(self):
        return RestoredExtraData(
            {"total": self._total, "last": self._last and self._last.isoformat()})

    @property
    def native_value(self):
        return round(self._total, 3)

    def _count(self):
        if not self.coordinator.last_update_success:
            return
        added, self._last = energy.new_energy(
            self.coordinator.data or [], self.coordinator.model_type,
            self._last, dt_util.utcnow())
        self._total += added

    @callback
    def _handle_coordinator_update(self):
        self._count()
        super()._handle_coordinator_update()
