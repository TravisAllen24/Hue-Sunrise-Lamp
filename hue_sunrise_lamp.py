"""Example script for using AIOHue connecting to a V2 Hue bridge."""

import asyncio
from enum import Enum, auto

import logging

from utils import get_nightlight_color, get_sunrise_brightness, get_sunrise_color
from aiohue.v2.controllers.lights import LightsController
from aiohue.v2.controllers.sensors import ButtonEvent
from aiohue.v2.controllers.events import EventType


class MODES(Enum):
    """Enum for the different modes of the Hue Sunrise Lamp."""

    LAMP = auto()
    NIGHT_LIGHT = auto()
    SUNRISE = auto()

class HueSunriseLamp:
    """Example class for controlling a Hue Sunrise Lamp."""

    def __init__(self, bridge):
        """Initialize the example."""
        self._bridge = bridge
        self._light: LightsController = bridge.lights
        self._light_id = self._light.items[0].id
        buttons = {b.metadata.control_id: b for b in bridge.sensors.button.items}
        self._pwr_button = buttons[1]
        self._up_button = buttons[2]
        self._down_button = buttons[3]
        self._hue_button = buttons[4]

        self._pwr = True
        self._lamp_brightness = 100
        self._nightlight_brightness = 10
        self.LAMP_COLOR: tuple[float, float, int] = (0.3127, 0.3290, 0)
        self._color = self.LAMP_COLOR
        self._mode = MODES.LAMP

        self._nightlight_delta = 5
        self._lamp_delta = 10

        self.logger = logging.getLogger("HueSunriseLamp")
        self.logger.debug("System finished initalization")

    async def __aenter__(self):
        self.logger.debug("System starting")
        await self.on(self._light_id)
        await self.set_brightness(self._lamp_brightness)
        await self.set_color(self.LAMP_COLOR)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.logger.debug("System exiting")
        await self.off(self._light_id)

##### Setters #####
    async def set_brightness(self, brightness: int):
        """Set brightness of lamp mode"""
        self.logger.debug(f"Setting brightness to {brightness}")
        await self._light.set_brightness(self._light_id, brightness)

    async def set_color(self, color: tuple[float, float, int]):
        """Set color of lamp mode"""
        self.logger.debug(f"Setting color to {color}")
        await self._light.set_color(self._light_id, *color)


##### Modes #####
    async def lamp(self):
        """Set light to lamp mode."""
        self.logger.debug("Setting mode to LAMP")
        await self.set_brightness(self._lamp_brightness)
        await self.set_color(self.LAMP_COLOR)

    async def nightlight(self):
        """Set light to nightlight mode."""
        self.logger.debug("Setting mode to NIGHTLIGHT")
        await self.set_brightness(self._nightlight_brightness)
        await self.set_color(get_nightlight_color(self._nightlight_brightness))

    async def sunrise(self):
        """Set light to sunrise mode."""
        self.logger.debug("Setting mode to SUNRISE")
        sunrise_brightness = get_sunrise_brightness()
        await self.set_brightness(sunrise_brightness)
        sunrise_color = get_sunrise_color()
        await self.set_color(sunrise_color)

    async def off(self, id):
        self.logger.debug("Setting power to OFF")
        await self._light.turn_off(id)

    async def on(self, id):
        self.logger.debug("Setting power to ON")
        await self._light.turn_on(id)


##### Handlers #####
    async def handle_mode(self):
        """Handle mode changes for the Hue Sunrise Lamp."""
        if self._mode == MODES.LAMP:
            """Set light to nightlight mode"""
            self._mode = MODES.NIGHT_LIGHT
            await self.nightlight()
        elif self._mode == MODES.NIGHT_LIGHT:
            """Set light to sunrise mode"""
            self._mode = MODES.SUNRISE
            await self.sunrise()
        elif self._mode == MODES.SUNRISE:
            """Set light to lamp mode"""
            self._mode = MODES.LAMP
            await self.lamp()

    async def handle_brightness(self, direction: int):
        if self._mode == MODES.LAMP:
            """Set brightness of lamp mode"""
            self._lamp_brightness = max(0, min(100, self._lamp_brightness + self._lamp_delta * direction))
            await self.set_brightness(self._lamp_brightness)

        elif self._mode == MODES.NIGHT_LIGHT:
            """Set brightness of nightlight mode"""
            self._nightlight_brightness = max(0, min(25, self._nightlight_brightness + self._nightlight_delta * direction))
            await self.set_brightness(self._nightlight_brightness)
            await self.set_color(get_nightlight_color(self._nightlight_brightness))


    async def handle_button(self, item, event):
        if event != ButtonEvent.INITIAL_PRESS:
            return

        if item.id == self._pwr_button.id:
            self._pwr = not self._pwr

            if self._pwr == True:
                await self.on(self._light_id)

            else:
                await self.off(self._light_id)

        if not self._pwr:
            return

        if item.id == self._up_button.id:
            await self.handle_brightness(direction=1)

        elif item.id == self._down_button.id:
            await self.handle_brightness(direction=-1)

        elif item.id == self._hue_button.id:
            await self.handle_mode()


    def _on_button(self, event_type, item):
        self.logger.debug(f"Button pressed: {item}")
        asyncio.create_task(self.handle_button(item, item.button.value))

    async def run(self):
        self.logger.debug("Subscribing to events...")
        self._bridge.sensors.button.subscribe(
            self._on_button, event_filter=EventType.RESOURCE_UPDATED
        )

        while True:
            await asyncio.sleep(5)
            if self._mode == MODES.SUNRISE and self._pwr:
                await self.sunrise()
