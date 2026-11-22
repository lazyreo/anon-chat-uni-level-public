from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message

from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^help$"))
async def help(bot: Client, message: Message | CallbackQuery):
    text = (
        "**Help**\n\n"
        "1. Verify with your school email.\n"
        "2. Fill in your profile.\n"
        "3. Tap **Find a friend** to match.\n\n"
        "> Chats are anonymous. **Share contact** only works if you both tap it."
    )
    await bot.reply(
        message,
        text=text,
        disable_web_page_preview=True,
        reply_markup=keyboard_utils.help_nav(),
    )
