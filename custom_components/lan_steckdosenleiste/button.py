"""Buttons „Alle ein“ / „Alle aus“."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import LeisteConfigEntry
from .coordinator import LeisteCoordinator
from .entity import LeisteEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LeisteConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities([LeisteAllButton(coordinator, True), LeisteAllButton(coordinator, False)])


class LeisteAllButton(LeisteEntity, ButtonEntity):
    def __init__(self, coordinator: LeisteCoordinator, on: bool) -> None:
        super().__init__(coordinator, "all_on" if on else "all_off")
        self._on = on
        self._attr_translation_key = "all_on" if on else "all_off"
        self._attr_icon = "mdi:power-plug" if on else "mdi:power-plug-off"

    async def async_press(self) -> None:
        await self.coordinator.async_set_all(self._on)
