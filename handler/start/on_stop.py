import pyrogram as pg
from loguru import logger

from app.database import close_db


@pg.client.Client.on_stop()
async def on_stop(client: pg.client.Client, *args, **kwargs):
    logger.info("Bot stopping...")
    await close_db()
    logger.info("Bot stopped.")
