from .project_config import DOMAIN  # unica fonte: deve coincidere con cartella e manifest
from .project_config import (  # noqa: F401
    DEVICE_HW_VERSION, DEVICE_MANUFACTURER, DEVICE_MODEL, DEVICE_SERIAL, DEVICE_SW_VERSION,
    DEVICE_TITLE,
)
CONF_GATEWAY = "gateway"
SCAN_INTERVAL_SECONDS = 180  # intervallo prudente: il cloud limita le richieste

# scaldabagni che usano le stesse chiamate "medPlantData"
SUPPORTED_WHE_TYPES = (3, 5, 6, 7, 8)
BOOST_WHE_TYPES = (3, 8)  # solo questi hanno la modalità boost
MIN_TEMP = 40.0
DEFAULT_MAX_TEMP = 80.0

# valore API -> stato in Home Assistant
MODES = {1: "manual", 5: "program", 9: "boost"}

SET_MAX_TEMP = "MedMaxSetpointTemperature"
SET_ANTILEG = "MedAntilegionellaOnOff"
