"""CONFIGURAZIONE CENTRALE dell'integrazione: nomi, versione, testi, tempi.

E' l'UNICO file da modificare per cambiare titoli, versione e messaggi.
Non importare nulla da Home Assistant qui dentro: lo legge anche lo script
tools/sync_config.py (fuori da HA) per rigenerare i file JSON.

Dopo aver cambiato qualcosa (versione, nome, testi, repository...):

    python tools/sync_config.py

riscrive manifest.json, hacs.json, strings.json, translations/*.json
e aggiorna titolo e link del README.
Il codice Python invece legge questo file direttamente, senza passaggi.
"""

# ----------------------------------------------------------------------------
# IDENTITA'
# ----------------------------------------------------------------------------
# DOMAIN deve coincidere con il nome della cartella custom_components/<DOMAIN>.
# Non cambiarlo se non rinomini anche la cartella (e le entita' gia' create si perderebbero).
DOMAIN = "ipbuild_raptor_lydos_ha_integration"

VERSION = "1.1.5"                          # versione che vede HACS / Home Assistant
NAME = "Raptor Boiler Tools"               # nome dell'integrazione (manifest, hacs.json, titoli)
DEVICE_TITLE = "ipbuild\u00ae Raptor Lydos"  # titolo della voce e del dispositivo in HA

# ----------------------------------------------------------------------------
# INFORMAZIONI DISPOSITIVO (riquadro in Home Assistant)
# ----------------------------------------------------------------------------
DEVICE_MANUFACTURER = "EXN"                # "di <costruttore>"
DEVICE_MODEL = "Ariston Lydos Wifi | scaldabagno"   # modello
DEVICE_SW_VERSION = None                   # "Firmware:" (None = non mostrato)
DEVICE_HW_VERSION = "v001"                 # "Hardware:" (None = non mostrato)
DEVICE_SERIAL = None                       # "Numero di serie:" (None = codice gateway Ariston)

# ----------------------------------------------------------------------------
# REPOSITORY / AUTORE
# ----------------------------------------------------------------------------
GITHUB_OWNER = "sviluppoEXN"
GITHUB_REPO = "ipbuild-raptor-lydos-ha-integration"
CODEOWNERS = ["@sviluppoEXN"]

# ----------------------------------------------------------------------------
# HOME ASSISTANT / CLOUD
# ----------------------------------------------------------------------------
HA_MIN_VERSION = "2025.1.0"
IOT_CLASS = "cloud_polling"
INTEGRATION_TYPE = "device"
CATEGORIES = ["climate.water_heaters"]  # categorie HA: da 1 a 3, la prima e' la principale
BASE_URL = "https://www.ariston-net.remotethermo.com/api/v2/"

# ----------------------------------------------------------------------------
# TEMPI
# ----------------------------------------------------------------------------
DEFAULT_SCAN_INTERVAL = 180     # secondi tra due letture (il cloud limita le richieste)
ENERGY_SCAN_MINUTES = 30        # minuti tra due letture dei consumi
REQUEST_TIMEOUT = 30            # secondi, timeout di ogni richiesta

# ----------------------------------------------------------------------------
# TESTI mostrati in Home Assistant (finiscono in strings.json e translations/<lingua>.json)
# La lingua "en" e' anche quella di strings.json. Per aggiungere una lingua copia un blocco.
# Le chiavi a sinistra NON vanno cambiate, solo i testi a destra.
# ----------------------------------------------------------------------------
TRANSLATIONS = {
    "en": {
        "user_title": "Ariston NET account",
        "username": "Email",
        "password": "Password",
        "device_title": "Choose the water heater",
        "device_field": "Device",
        "reauth_title": "New password",
        "error_invalid_auth": "Wrong email or password",
        "error_cannot_connect": "Cannot reach Ariston cloud",
        "abort_no_devices": "No supported water heater found. Devices on the account: {found}",
        "abort_already_configured": "Already configured",
        "abort_reauth_successful": "Access updated",
        "modes": {
            "night": "Night",
            "imemory": "i-Memory",
            "green": "Green",
            "comfort": "Comfort",
            "fast": "Fast",
            "auto": "Auto",
            "green_plus": "Green Plus",
            "manual": "Manual",
            "program": "Program",
            "boost": "Boost",
        },
        "names": {
            "reqshw": "Requested showers",
            "boost": "Boost",
            "temp": "Water temperature",
            "procreqtemp": "Process temperature",
            "avshw": "Available showers",
            "rmtm": "Remaining time",
            "energy_day": "Energy last 24 hours",
            "energy_week": "Energy last week",
            "energy_month": "Energy last month",
            "energy_year": "Energy last year",
            "energy_total": "Total energy",
            "heatreq": "Heating",
            "antileg": "Anti-legionella cycle",
            "eco": "Eco",
            "medantilegionellaonoff": "Anti-legionella",
            "medmaxsetpointtemperature": "Maximum temperature",
        },
    },
    "it": {
        "user_title": "Account Ariston NET",
        "username": "Email",
        "password": "Password",
        "device_title": "Scegli lo scaldabagno",
        "device_field": "Dispositivo",
        "reauth_title": "Nuova password",
        "error_invalid_auth": "Email o password errate",
        "error_cannot_connect": "Cloud Ariston non raggiungibile",
        "abort_no_devices": "Nessuno scaldabagno supportato. Dispositivi sull'account: {found}",
        "abort_already_configured": "Già configurato",
        "abort_reauth_successful": "Accesso aggiornato",
        "modes": {
            "night": "Notte",
            "imemory": "i-Memory",
            "green": "Green",
            "comfort": "Comfort",
            "fast": "Veloce",
            "auto": "Auto",
            "green_plus": "Green Plus",
            "manual": "Manuale",
            "program": "Programma",
            "boost": "Boost",
        },
        "names": {
            "reqshw": "Docce richieste",
            "boost": "Boost",
            "temp": "Temperatura acqua",
            "procreqtemp": "Temperatura in lavorazione",
            "avshw": "Docce disponibili",
            "rmtm": "Tempo rimanente",
            "energy_day": "Consumo ultime 24 ore",
            "energy_week": "Consumo ultima settimana",
            "energy_month": "Consumo ultimo mese",
            "energy_year": "Consumo ultimo anno",
            "energy_total": "Energia totale",
            "heatreq": "In riscaldamento",
            "antileg": "Ciclo antilegionella",
            "eco": "Eco",
            "medantilegionellaonoff": "Antilegionella",
            "medmaxsetpointtemperature": "Temperatura massima",
        },
    },
}
