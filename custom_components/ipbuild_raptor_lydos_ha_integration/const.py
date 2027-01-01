from .project_config import DOMAIN  # unica fonte: deve coincidere con cartella e manifest
from .project_config import (  # noqa: F401
    DEVICE_HW_VERSION, DEVICE_MANUFACTURER, DEVICE_MODEL, DEVICE_SERIAL, DEVICE_SW_VERSION,
    DEVICE_TITLE,
)
CONF_GATEWAY = "gateway"
SCAN_INTERVAL_SECONDS = 180  # intervallo prudente: il cloud limita le richieste

from .models import MODELS

SUPPORTED_WHE_TYPES = tuple(MODELS)
MIN_TEMP = 40.0
DEFAULT_MAX_TEMP = 80.0
