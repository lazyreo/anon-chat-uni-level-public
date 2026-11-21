from pyrogram.client import Client
from pyrogram import filters
from pyrogram.types import Message


@Client.on_message(filters.command("start") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^start$"))
async def start(bot: Client, message: Message):
    text = "Start message"
    await bot.reply(message, text)
