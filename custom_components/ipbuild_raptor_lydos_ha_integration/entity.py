from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DEVICE_HW_VERSION, DEVICE_MANUFACTURER, DEVICE_MODEL, DEVICE_SERIAL, DEVICE_SW_VERSION,
    DEVICE_TITLE, DOMAIN,
)
from .coordinator import BoilerCoordinator


class BoilerEntity(CoordinatorEntity[BoilerCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: BoilerCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_translation_key = key.lower()
        self._attr_unique_id = f"{coordinator.gw}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.gw)},
            manufacturer=DEVICE_MANUFACTURER,
            model=DEVICE_MODEL,
            name=DEVICE_TITLE,
            sw_version=DEVICE_SW_VERSION,
            hw_version=DEVICE_HW_VERSION,
            serial_number=DEVICE_SERIAL or coordinator.gw,
        )

    @property
    def data(self) -> dict:
        return self.coordinator.data["data"]

    @property
    def settings(self) -> dict:
        return self.coordinator.data["settings"]
