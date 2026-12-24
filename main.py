import asyncio
import logging

from aiohue import HueBridgeV2

from event_logger import get_logger
from hue_sunrise_lamp import HueSunriseLamp

logger = logging.getLogger("HueSunriseLamp")


async def main(host: str, appkey: str):
    """Run Main execution."""
    get_logger(None, "hue_sunrise_lamp.log")

    async with HueBridgeV2(host, appkey) as bridge:
        logger.debug("Connected to bridge: %s", bridge.bridge_id)
        logger.info("Bridge device: %s", bridge.config.bridge_device)

        logger.debug("Found devices:")
        for item in bridge.devices:
            logger.debug(" - %s", item.metadata.name)

        async with HueSunriseLamp(bridge) as lamp:
            await lamp.run()


if __name__ == "__main__":
    asyncio.run(main(host="hostname", appkey="12345"))
