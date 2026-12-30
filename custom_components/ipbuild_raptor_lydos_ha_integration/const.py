from .project_config import (  # noqa: F401
    BASE_URL, DEFAULT_SCAN_INTERVAL, DEVICE_HW_VERSION, DEVICE_MANUFACTURER, DEVICE_MODEL,
    DEVICE_SERIAL, DEVICE_SW_VERSION, DEVICE_TITLE, DOMAIN, ENERGY_SCAN_MINUTES, REQUEST_TIMEOUT,
)

CONF_GATEWAY = "gateway"

WHE_TYPE_LYDOS = 3
MIN_TEMP = 40.0
DEFAULT_MAX_TEMP = 80.0

# valore API -> stato in Home Assistant
MODES = {1: "manual", 5: "program", 9: "boost"}

SET_MAX_TEMP = "MedMaxSetpointTemperature"
SET_ANTILEG = "MedAntilegionellaOnOff"
