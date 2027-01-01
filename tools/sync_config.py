#!/usr/bin/env python3
"""Rigenera i JSON (e titolo/link del README) a partire da project_config.py.

    python tools/sync_config.py          # riscrive i file
    python tools/sync_config.py --check  # non scrive, esce con errore se i file non sono allineati
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
found = list((ROOT / "custom_components").glob("*/project_config.py"))
if len(found) != 1:
    sys.exit("Serve un solo custom_components/<DOMAIN>/project_config.py")

# project_config.py viene caricato dal percorso: cosi' non serve Home Assistant installato
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("project_config", found[0])
cfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cfg)

COMP = found[0].parent
if COMP.name != cfg.DOMAIN:
    sys.exit(f"DOMAIN ({cfg.DOMAIN}) deve coincidere col nome della cartella ({COMP.name})")

repo_url = f"https://github.com/{cfg.GITHUB_OWNER}/{cfg.GITHUB_REPO}"

PLATFORM_KEYS = {
    "sensor": ("temp", "procreqtemp", "avshw", "rmtm", "energy_day", "energy_week",
               "energy_month", "energy_year", "energy_total"),
    "binary_sensor": ("heatreq", "antileg"),
    "switch": ("eco", "boost", "medantilegionellaonoff"),
    "number": ("medmaxsetpointtemperature", "reqshw"),
}


def texts(t: dict) -> dict:
    entity = {"water_heater": {"boiler": {"state": t["modes"]}}}
    for platform, keys in PLATFORM_KEYS.items():
        entity[platform] = {k: {"name": t["names"][k]} for k in keys}
    return {
        "config": {
            "step": {
                "user": {"title": t["user_title"],
                         "data": {"username": t["username"], "password": t["password"]}},
                "device": {"title": t["device_title"], "data": {"gateway": t["device_field"]}},
                "reauth_confirm": {"title": t["reauth_title"], "data": {"password": t["password"]}},
            },
            "error": {k: t[f"error_{k}"] for k in ("invalid_auth", "cannot_connect")},
            "abort": {k: t[f"abort_{k}"]
                      for k in ("no_devices", "already_configured", "reauth_successful")},
        },
        "entity": entity,
    }


def source_strings(t: dict) -> dict:
    """strings.json: i testi ripetuti vanno scritti come riferimento (richiesto da hassfest)."""
    data = texts(t)
    data["config"]["step"]["reauth_confirm"]["data"]["password"] = (
        f"[%key:component::{cfg.DOMAIN}::config::step::user::data::password%]")
    return data


def dump(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


files: dict[Path, str] = {
    # hassfest vuole domain e name per primi, poi le chiavi in ordine alfabetico
    COMP / "manifest.json": dump({
        "domain": cfg.DOMAIN,
        "name": cfg.NAME,
        "categories": cfg.CATEGORIES,
        "codeowners": cfg.CODEOWNERS,
        "config_flow": True,
        "documentation": repo_url,
        "integration_type": cfg.INTEGRATION_TYPE,
        "iot_class": cfg.IOT_CLASS,
        "issue_tracker": f"{repo_url}/issues",
        "requirements": [],
        "version": cfg.VERSION,
    }),
    ROOT / "hacs.json": dump({"name": cfg.NAME, "homeassistant": cfg.HA_MIN_VERSION}),
    COMP / "strings.json": dump(source_strings(cfg.TRANSLATIONS["en"])),
}
for lang, t in cfg.TRANSLATIONS.items():
    files[COMP / "translations" / f"{lang}.json"] = dump(texts(t))

# README: titolo, nome in grassetto, link al repository e cartella
readme = ROOT / "README.md"
if readme.exists():
    s = readme.read_text(encoding="utf-8")
    s = re.sub(r"\A# .*", lambda _: f"# {cfg.NAME}", s)
    s = re.sub(r"aggiungi \*\*.*?\*\*", lambda _: f"aggiungi **{cfg.NAME}**", s)
    # solo i link al proprio repository, non quelli dei crediti
    s = re.sub(r"https://github\.com/[\w.-]+/[\w.-]*raptor[\w.-]*", lambda _: repo_url, s)
    s = re.sub(r"owner=[\w.-]+&repository=[\w.-]+",
               lambda _: f"owner={cfg.GITHUB_OWNER}&repository={cfg.GITHUB_REPO}", s)
    s = re.sub(r"custom_components/\w+", lambda _: f"custom_components/{cfg.DOMAIN}", s)
    files[readme] = s

check = "--check" in sys.argv
stale = []
for path, new in files.items():
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != new:
        stale.append(path)
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(new, encoding="utf-8", newline="\n")

rel = lambda p: p.relative_to(ROOT)
if check:
    if stale:
        sys.exit("Non allineati con project_config.py:\n  " + "\n  ".join(str(rel(p)) for p in stale))
    print("OK: tutti i file sono allineati.")
else:
    print("Aggiornati:" if stale else "Nessuna modifica, era gia' tutto allineato.")
    for p in stale:
        print("  ", rel(p))
