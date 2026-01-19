from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from aiogram.filters import CommandStart, StateFilter

from i18n import _

from crud import users as crud_users
from keyboards.reply.main_keyboard import main_keyboard

router = Router()



@router.message(CommandStart(), StateFilter("*"))
async def cmd_start(message: Message, state: FSMContext):
    data = await state.get_data()
    warning_message_id = data.get("warning_message_id")
    buy_script_message_id = data.get("buy_script_message_id")

    if warning_message_id:
        try:
            await message.bot.edit_message_reply_markup(
                chat_id=message.chat.id,
                message_id=warning_message_id,
                reply_markup=None,
            )
        except TelegramBadRequest:
            pass

    if buy_script_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=buy_script_message_id,
            )
        except TelegramBadRequest:
            pass

    user, created = await crud_users.get_or_create_user(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
    )

    await message.answer(_("welcome_new") if created else _("welcome_back"))
    await message.answer(_("hello_bot"))

    await message.answer(
        _("user_id_msg").format(user_id=user.telegram_id),
        reply_markup=main_keyboard(),
    )




