"""Kleiner HTTP-Client für die Arduino-Steckdosenleiste (UIPEthernet-Firmware).

Firmware-Verhalten:
  GET /          -> {"status":{"0":1,"1":1,"2":0,"3":1}}   (0 = Relais an, da aktiv LOW)
  GET /?s0=1     -> Steckdose 0 ein, Antwort = Status
  GET /?s0=0     -> Steckdose 0 aus, Antwort = Status
  GET /?temp     -> {"dht":{"temp":"21.00","hum":"45.00"}}

Der Arduino kann nur eine Verbindung gleichzeitig bedienen, daher werden alle
Anfragen über einen Lock serialisiert.
"""

from __future__ import annotations

import asyncio
import json
import math
from typing import Any

import aiohttp
from yarl import URL

from .const import OUTLET_COUNT, REQUEST_TIMEOUT


class SteckdosenleisteError(Exception):
    """Gerät nicht erreichbar oder ungültige Antwort."""


class SteckdosenleisteApi:
    """Zugriff auf eine Steckdosenleiste."""

    def __init__(self, session: aiohttp.ClientSession, host: str, port: int = 80) -> None:
        self._session = session
        self._host = host
        self._port = port
        self._lock = asyncio.Lock()

    async def _request(self, query: str | None = None) -> dict[str, Any]:
        url = f"http://{self._host}:{self._port}/"
        if query:
            url += f"?{query}"
        async with self._lock:
            try:
                async with asyncio.timeout(REQUEST_TIMEOUT):
                    # encoded=True, damit "?temp" nicht zu "?temp=" umgeschrieben wird
                    async with self._session.get(
                        URL(url, encoded=True),
                        headers={"Connection": "close"},
                    ) as resp:
                        raw = await resp.read()
            except (aiohttp.ClientError, TimeoutError, OSError) as err:
                raise SteckdosenleisteError(f"Keine Verbindung zu {self._host}: {err}") from err
            # Dem Arduino kurz Luft lassen, bevor die nächste Anfrage kommt
            await asyncio.sleep(0.1)

        text = raw.decode("utf-8", errors="ignore")
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end == -1:
            raise SteckdosenleisteError(f"Ungültige Antwort: {text!r}")
        try:
            return json.loads(text[start : end + 1])
        except ValueError as err:
            raise SteckdosenleisteError(f"Ungültiges JSON: {text!r}") from err

    @staticmethod
    def _parse_status(data: dict[str, Any]) -> dict[int, bool]:
        try:
            status = data["status"]
            # Relais sind aktiv LOW: 0 = eingeschaltet
            return {i: int(status[str(i)]) == 0 for i in range(OUTLET_COUNT)}
        except (KeyError, TypeError, ValueError) as err:
            raise SteckdosenleisteError(f"Unerwarteter Status: {data!r}") from err

    async def async_get_status(self) -> dict[int, bool]:
        """Schaltzustand aller Steckdosen (True = an)."""
        return self._parse_status(await self._request())

    async def async_set_outlet(self, index: int, on: bool) -> dict[int, bool]:
        """Eine Steckdose schalten, liefert den neuen Status zurück."""
        return self._parse_status(await self._request(f"s{index}={'1' if on else '0'}"))

    async def async_set_all(self, on: bool) -> dict[int, bool]:
        """Alle Steckdosen schalten."""
        return self._parse_status(await self._request("allon" if on else "alloff"))

    async def async_get_climate(self) -> tuple[float | None, float | None]:
        """Temperatur (°C) und Luftfeuchte (%) des DHT11."""
        data = await self._request("temp")
        try:
            dht = data["dht"]
            return _to_float(dht.get("temp")), _to_float(dht.get("hum"))
        except (KeyError, TypeError, AttributeError) as err:
            raise SteckdosenleisteError(f"Unerwartete DHT-Antwort: {data!r}") from err


def _to_float(value: Any) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(result) else result
