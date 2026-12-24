import asyncio
from aiohue.util import create_app_key

async def main():
    print(await create_app_key("10.0.0.2", "hue-sunrise-lamp#pi-zero"))

asyncio.run(main())