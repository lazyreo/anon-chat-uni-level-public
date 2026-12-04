from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, Message
from pyrogram.types.messages_and_media import LinkPreviewOptions

from utils import keyboard_utils


@Client.on_callback_query(filters.regex("^help$"))
async def help(bot: Client, message: Message | CallbackQuery):
    text = (
        "❓ **Help**\n\n"
        "✉️ Verify with your school email.\n"
        "👤 Fill in your profile.\n"
        "🔍 Tap **Find a friend** to match.\n"
        "🛑 **/stop** ends the current chat.\n\n"
        "> Chats are anonymous.\n"
        "> **📇 Share contact** only works if you both tap it.\n"
        "> **🚪 Log out** is under **Profile**."
    )
    await bot.reply(
        message,
        text=text,
        link_preview_options=LinkPreviewOptions(is_disabled=True),
        reply_markup=keyboard_utils.help_menu(),
    )