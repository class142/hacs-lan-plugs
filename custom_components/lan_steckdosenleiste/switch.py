"""Die vier Steckdosen als Schalter."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchDeviceClass, SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import LeisteConfigEntry
from .const import OUTLET_COUNT
from .coordinator import LeisteCoordinator
from .entity import LeisteEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: LeisteConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(LeisteOutlet(coordinator, i) for i in range(OUTLET_COUNT))


class LeisteOutlet(LeisteEntity, SwitchEntity):
    _attr_device_class = SwitchDeviceClass.OUTLET
    _attr_translation_key = "outlet"

    def __init__(self, coordinator: LeisteCoordinator, index: int) -> None:
        super().__init__(coordinator, f"outlet_{index}")
        self._index = index
        self._attr_translation_placeholders = {"number": str(index + 1)}

    @property
    def is_on(self) -> bool | None:
        return self.coordinator.data.outlets.get(self._index)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_outlet(self._index, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_outlet(self._index, False)
