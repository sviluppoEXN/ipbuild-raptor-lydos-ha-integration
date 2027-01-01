"""Client minimo per il cloud Ariston NET (solo scaldabagni Velis "med")."""
from __future__ import annotations

import asyncio
import re
import time
from typing import Any

import aiohttp

try:
    from .project_config import BASE_URL, REQUEST_TIMEOUT
except ImportError:  # caricato da solo da tools/test_api.py
    import pathlib
    import runpy

    _CFG = runpy.run_path(str(pathlib.Path(__file__).with_name("project_config.py")))
    BASE_URL, REQUEST_TIMEOUT = _CFG["BASE_URL"], _CFG["REQUEST_TIMEOUT"]
USER_AGENT = "RestSharp/106.11.7.0"


class AristonError(Exception):
    """Errore di comunicazione."""


class AristonAuthError(AristonError):
    """Credenziali rifiutate."""


class AristonApi:
    def __init__(self, session: aiohttp.ClientSession, username: str, password: str) -> None:
        self._session = session
        self._username = username
        self._password = password
        self._token = ""
        self._blocked_until = 0.0

    async def _request(self, method: str, path: str, body: Any = None,
                       *, retry: bool = True) -> Any:
        if time.time() < self._blocked_until:
            raise AristonError("Limite richieste del cloud: attendo")
        is_login = path == "accounts/login"
        headers = {"User-Agent": USER_AGENT, "ar.authToken": self._token}
        try:
            async with self._session.request(
                method, BASE_URL + path, json=body, headers=headers,
                timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
            ) as resp:
                if resp.status == 429:
                    match = re.search(r"blocked for (\d+) seconds", await resp.text())
                    wait = int(match.group(1)) if match else 120
                    self._blocked_until = time.time() + wait
                    raise AristonError(f"Troppe richieste, bloccato per {wait} s")
                if is_login and 400 <= resp.status < 500:
                    raise AristonAuthError(f"Login rifiutato (HTTP {resp.status})")
                # 405 = token scaduto: nuovo login e un solo nuovo tentativo
                expired = resp.status == 405 and retry
                if not expired:
                    if resp.status >= 400:
                        raise AristonError(f"HTTP {resp.status} su {method} {path.split('/')[0]}")
                    raw = await resp.read()
                    return await resp.json(content_type=None) if raw.strip() else None
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise AristonError(f"Errore di rete o risposta non valida: {err!r}") from err
        await self.login()
        return await self._request(method, path, body, retry=False)

    async def login(self) -> None:
        data = await self._request(
            "POST", "accounts/login",
            {"usr": self._username, "pwd": self._password}, retry=False,
        )
        if not data or not data.get("token"):
            raise AristonAuthError("Nessun token nella risposta")
        self._token = data["token"]

    async def get_plants(self) -> list[dict[str, Any]]:
        return await self._request("GET", "velis/plants") or []

    async def get_data(self, gw: str) -> dict[str, Any]:
        data = await self._request("GET", f"velis/medPlantData/{gw}")
        if not data:
            raise AristonError("Nessun dato dal dispositivo")
        return data

    async def get_consumptions(self, gw: str) -> list[dict[str, Any]]:
        return await self._request(
            "GET", f"remote/reports/{gw}/consSequencesApi8?usages=Dhw") or []

    async def get_settings(self, gw: str) -> dict[str, Any]:
        return await self._request("GET", f"velis/medPlantData/{gw}/plantSettings") or {}

    async def _post(self, gw: str, action: str, body: Any) -> None:
        await self._request("POST", f"velis/medPlantData/{gw}/{action}", body)

    async def set_temperature(self, gw: str, value: float) -> None:
        await self._post(gw, "temperature", {"new": value})

    async def set_mode(self, gw: str, value: int) -> None:
        await self._post(gw, "mode", {"new": value})

    async def set_power(self, gw: str, value: bool) -> None:
        await self._post(gw, "switch", value)

    async def set_eco(self, gw: str, value: bool) -> None:
        await self._post(gw, "switchEco", value)

    async def set_setting(self, gw: str, name: str, new: float, old: float) -> None:
        await self._post(gw, "plantSettings", {name: {"new": new, "old": old}})
