# Raptor Boiler Tools

Integrazione Home Assistant per Ariston Lydos Wifi (cloud Ariston NET).

[![Apri Home Assistant e aggiungi il repository a HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sviluppoEXN&repository=ipbuild-raptor-lydos-ha-integration&category=integration)

## Installazione
1. In HACS aggiungi https://github.com/sviluppoEXN/ipbuild-raptor-lydos-ha-integration come *Repository personalizzato*, categoria *Integrazione*, e installa.
2. Riavvia Home Assistant.
3. In *Impostazioni > Dispositivi e servizi* aggiungi **Raptor Boiler Tools**.

In alternativa copia `custom_components/ipbuild_raptor_lydos_ha_integration` in `config/custom_components/`.

## API
Base: `https://www.ariston-net.remotethermo.com/api/v2/` (non ufficiale, può cambiare).
Header: `ar.authToken: <token>`.

| Metodo | Percorso | Corpo |
|---|---|---|
| POST | `accounts/login` | `{"usr": "...", "pwd": "..."}` -> `token` |
| GET | `velis/plants` | elenco (`gw`, `name`, `wheType`) |
| GET | `velis/medPlantData/{gw}` | stato |
| GET | `velis/medPlantData/{gw}/plantSettings` | impostazioni |
| POST | `velis/medPlantData/{gw}/temperature` | `{"new": 60}` |
| POST | `velis/medPlantData/{gw}/mode` | `{"new": 1}` (1 manuale, 5 programma, 9 boost) |
| POST | `velis/medPlantData/{gw}/switch` | `true` / `false` |
| POST | `velis/medPlantData/{gw}/switchEco` | `true` / `false` |
| POST | `velis/medPlantData/{gw}/plantSettings` | `{"MedAntilegionellaOnOff": {"new": 1.0, "old": 0.0}}` |
| GET | `remote/reports/{gw}/consSequencesApi8?usages=Dhw` | consumi: serie `k` tipo, `p` periodo (1-4), `v` valori |

## Crediti
Endpoint ricavati da fustom/ariston-remotethermo-home-assistant-v3 e dalla libreria
`ariston` 0.19.27 (vedi il file LICENSE del progetto originale, MIT).
