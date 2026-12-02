"""Zentrales Polling der Steckdosenleiste."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SteckdosenleisteApi, SteckdosenleisteError
from .const import CONF_ENABLE_CLIMATE, CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


@dataclass
class LeisteData:
    outlets: dict[int, bool]
    temperature: float | None = None
    humidity: float | None = None


class LeisteCoordinator(DataUpdateCoordinator[LeisteData]):
    """Fragt Status (und optional DHT11) zyklisch ab."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: SteckdosenleisteApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self.api = api
        self.climate_enabled: bool = entry.options.get(CONF_ENABLE_CLIMATE, True)

    async def _async_update_data(self) -> LeisteData:
        try:
            outlets = await self.api.async_get_status()
        except SteckdosenleisteError as err:
            raise UpdateFailed(str(err)) from err

        temperature = humidity = None
        if self.climate_enabled:
            try:
                temperature, humidity = await self.api.async_get_climate()
            except SteckdosenleisteError as err:
                _LOGGER.debug("DHT11 nicht lesbar: %s", err)

        return LeisteData(outlets, temperature, humidity)

    async def async_set_outlet(self, index: int, on: bool) -> None:
        try:
            outlets = await self.api.async_set_outlet(index, on)
        except SteckdosenleisteError as err:
            raise HomeAssistantError(str(err)) from err
        self.async_set_updated_data(replace(self.data, outlets=outlets))

    async def async_set_all(self, on: bool) -> None:
        try:
            outlets = await self.api.async_set_all(on)
        except SteckdosenleisteError as err:
            raise HomeAssistantError(str(err)) from err
        self.async_set_updated_data(replace(self.data, outlets=outlets))
