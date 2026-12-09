from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from utils import keyboard_utils, ui_copy


@Client.on_callback_query(filters.regex("^profile_nick$"))
async def profile_nick(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_nickname)
    await query.answer()
    await bot.reply(
        query,
        (
            "✏️ **Edit nickname**\n\n"
            "Send the new nickname in chat.\n\n"
            "> Shown to matches — keep it friendly."
        ),
        reply_markup=keyboard_utils.profile_menu(),
    )


@Client.on_callback_query(filters.regex("^profile_gender$"))
async def profile_gender(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_gender)
    await query.answer()
    await bot.reply(
        query,
        ui_copy.gender_prompt_text(),
        reply_markup=keyboard_utils.gender_picker(
            extra_rows=keyboard_utils.profile_back_row()
        ),
    )


@Client.on_callback_query(filters.regex("^profile_grade$"))
async def profile_grade(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_grade)
    await query.answer()
    await bot.reply(
        query,
        ui_copy.year_prompt_text(),
        reply_markup=keyboard_utils.year_picker(
            extra_rows=keyboard_utils.profile_back_row()
        ),
    )


@Client.on_callback_query(filters.regex("^profile_school$"))
async def profile_school(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_school)
    await query.answer()
    await bot.reply(
        query,
        ui_copy.school_prompt_text(),
        reply_markup=keyboard_utils.school_picker(
            extra_rows=keyboard_utils.profile_back_row()
        ),
    )


@Client.on_callback_query(filters.regex("^profile_interests$"))
async def profile_interests(bot: Client, query: CallbackQuery):
    await user_repository.set_state(query.from_user.id, UserState.editing_interests)
    await query.answer()
    await bot.reply(
        query,
        ui_copy.interests_prompt_text(),
        reply_markup=keyboard_utils.profile_menu(),
    )