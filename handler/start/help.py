from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from utils import keyboard_utils


@Client.on_message(filters.command("help") & filters.private & filters.incoming)
@Client.on_callback_query(filters.regex("^help$"))
async def help(bot: Client, message: Message | CallbackQuery):
    text = (
        "**How it works**\n\n"
        "1. Verify with your school email.\n"
        "2. Add a short profile (nickname, grade, interests).\n"
        "3. Tap **Find a friend** to match anonymously.\n\n"
        "> Chats are relayed through the bot. Usernames stay hidden "
        "unless **both** people tap **Share contact**."
    )
    rows = list(keyboard_utils.main_menu().inline_keyboard)
    rows.append([InlineKeyboardButton("Back", callback_data="start")])
    await bot.reply(
        message,
        text=text,
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup(rows),
    )