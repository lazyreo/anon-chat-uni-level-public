from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import CallbackQuery

from model.enums import UserState
from repository import user_repository
from service import profile_service
from utils import keyboard_utils, ui_copy
from utils.keyboard import GENDER_OPTIONS, SCHOOL_OPTIONS, YEAR_OPTIONS


async def _invalid_state(query: CallbackQuery, expected: UserState) -> bool:
    user = await user_repository.get_user_by_user_id(query.from_user.id)
    if not user or user.state != expected.value:
        await query.answer("Use the latest menu above.", show_alert=True)
        return True
    return False


@Client.on_callback_query(filters.regex(r"^pick_g:(\d+)$"))
async def pick_gender(bot: Client, query: CallbackQuery):
    idx = int(query.matches[0].group(1))
    if idx < 0 or idx >= len(GENDER_OPTIONS):
        return await query.answer("Invalid option.", show_alert=True)
    if await _invalid_state(query, UserState.editing_gender):
        return

    uid = query.from_user.id
    label = GENDER_OPTIONS[idx]
    profile = await user_repository.get_profile_fields(uid)
    advancing = profile.interests is None
    await profile_service.save_gender(uid, label, advance=advancing)

    await query.answer()
    if advancing:
        await bot.reply(
            query,
            ui_copy.year_prompt_text(),
            reply_markup=keyboard_utils.year_picker(),
        )
    else:
        await bot.reply(
            query,
            f"✅ **Gender updated** — {label}",
            reply_markup=keyboard_utils.profile_menu(),
        )


@Client.on_callback_query(filters.regex(r"^pick_y:(\d+)$"))
async def pick_year(bot: Client, query: CallbackQuery):
    idx = int(query.matches[0].group(1))
    if idx < 0 or idx >= len(YEAR_OPTIONS):
        return await query.answer("Invalid option.", show_alert=True)
    if await _invalid_state(query, UserState.editing_grade):
        return

    uid = query.from_user.id
    label = YEAR_OPTIONS[idx]
    profile = await user_repository.get_profile_fields(uid)
    advancing = profile.interests is None
    await profile_service.save_grade(uid, label, advance=advancing)

    await query.answer()
    if advancing:
        await bot.reply(
            query,
            ui_copy.school_prompt_text(),
            reply_markup=keyboard_utils.school_picker(),
        )
    else:
        await bot.reply(
            query,
            f"✅ **Year updated** — {label}",
            reply_markup=keyboard_utils.profile_menu(),
        )


@Client.on_callback_query(filters.regex(r"^pick_s:(\d+)$"))
async def pick_school(bot: Client, query: CallbackQuery):
    idx = int(query.matches[0].group(1))
    if idx < 0 or idx >= len(SCHOOL_OPTIONS):
        return await query.answer("Invalid option.", show_alert=True)
    if await _invalid_state(query, UserState.editing_school):
        return

    uid = query.from_user.id
    label = SCHOOL_OPTIONS[idx]
    profile = await user_repository.get_profile_fields(uid)
    advancing = profile.interests is None
    await profile_service.save_school(uid, label, advance=advancing)

    await query.answer()
    if advancing:
        await bot.reply(query, ui_copy.interests_prompt_text())
    else:
        await bot.reply(
            query,
            f"✅ **School updated** — {label}",
            reply_markup=keyboard_utils.profile_menu(),
        )