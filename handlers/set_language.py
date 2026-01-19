from aiogram import F, Router, types

from i18n_helper import BothI18nContext, set_lang
from crud import users as crud_users
from i18n import _select_language_
from keyboards.reply.main_keyboard import main_keyboard
from keyboards.inline import choose_language_inline_kb as choose_lang_kb
router = Router()

@router.message(F.text.startswith("/lang"))
async def cmd_lang(message: types.Message):
    parts = message.text.split()
    if len(parts) == 1:
        return await message.answer(_select_language_("use_language_command"), reply_markup=choose_lang_kb.choose_language_inline())

    lang = parts[1].lower()
    if lang not in ("ru", "en", "uz"):
        return await message.answer(_select_language_("invalid_language"))

    await crud_users.update_language(message.from_user.id, lang)

    with BothI18nContext(lang):
        await message.answer(_select_language_("language_successfully_changed"), reply_markup=main_keyboard())


@router.callback_query(F.data.startswith("choose_language:"))
async def choose_language_inline(callback_query: types.CallbackQuery):
    await callback_query.answer()
    lang = callback_query.data.split(":")[1]
    await crud_users.update_language(callback_query.from_user.id, lang)

    with BothI18nContext(lang):
        await callback_query.message.answer(_select_language_("language_successfully_changed"), reply_markup=main_keyboard())
