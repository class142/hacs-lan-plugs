"""Gemeinsame Basisklasse."""

from __future__ import annotations

from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DEFAULT_PORT, DOMAIN
from .coordinator import LeisteCoordinator


class LeisteEntity(CoordinatorEntity[LeisteCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: LeisteCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        host = entry.data[CONF_HOST]
        port = entry.data.get(CONF_PORT, DEFAULT_PORT)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="DIY",
            model="Arduino LAN-Steckdosenleiste",
            sw_version="0.1",
            configuration_url=f"http://{host}:{port}/",
        )
