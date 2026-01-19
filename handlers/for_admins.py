from datetime import datetime
from idlelib.undo import Command

from aiogram import Router, F, types
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import StateFilter
from scipy.special import pro_cv

from crud import users as crud_users
from crud import promocode as crud_promocode
from states.user import  BuyScriptState
from i18n import _buy_script_, _
from keyboards.inline import buy_script_inline_keyboard
from core.configs import settings
from api_responses import api_crud
from models import users as users_models
from . buy_script import REQUESTS_BUY_SCRIPT
from utils import generate_promo_code


router = Router()


@router.callback_query(F.data.startswith("confirm_payment_admin:"))
async def admin_confirm_payment(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    buy_key = query.data.split(":")[1]
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    admin_msg = req.get("admin_messages")
    script = await api_crud.create_script(status="active")

    caption = _buy_script_("text_payment_confirmed_admin").format(
        date=req.get("date"),
        total_sum=req.get("total_sum"),
        first_name=req.get("first_name"),
        last_name=req.get("last_name"),
        username=req.get("username"),
        user_id=req.get("user_id"),
        script=script.get("data").get("name")
    )
    if req.get("promocode"):
        caption = _buy_script_("text_payment_confirmed_admin_with_promo").format(
            date=req.get("date"),
            total_sum=req.get("total_sum"),
            promocode=req.get("promocode"),
            first_name=req.get("first_name"),
            last_name=req.get("last_name"),
            username=req.get("username"),
            user_id=req.get("user_id"),
            script=script.get("data").get("name")
        )

    for admin_id, msg_id in admin_msg.items():
        try:
            await query.bot.edit_message_caption(
                chat_id=admin_id,
                message_id=msg_id,
                caption=caption,
                reply_markup=None,
                parse_mode="HTML"
            )
        except TelegramBadRequest:
            pass

    print(script)

    user, _ = await crud_users.get_or_create_user(req.get("user_id"))

    if user.bonus_status >= settings.BONUS_STATUS_FOR_ACCEPT_SCRIPT:
        promo_code = generate_promo_code.generate_promocode()
        await crud_promocode.create_promocode(
            code=promo_code,
            discount=settings.DISCOUNT_FOR_ACCEPT_SCRIPT,
            valid_from=datetime.now()
        )
        await query.bot.send_message(
            chat_id=req.get("user_id"),
            text=promo_code
        )
        await crud_users.reset_bonus_status(telegram_id=req.get("user_id"))


    # add bonus status
    await crud_users.add_bonus_status(telegram_id=req.get("user_id"))
    await crud_users.add_script(script=script.get("data").get("name"), telegram_id=req.get("user_id"), script_type=users_models.ScriptType.Regular)

    # user_lang = await crud_users.get_user_settings(req.get("user_id"))
    # try:
    #     await query.bot.send_photo(
    #         chat_id=req.get("user_id"),
    #         photo=req.get("photo"),
    #         caption=_buy_script_("text_payment_sended_accept_admin", locale=user_lang.language).format(script=script.get("data").get("name")),
    #         parse_mode="HTML"
    #     )
    # except TelegramBadRequest:
    #     pass

    user_lang = await crud_users.get_user_settings(req.get("user_id"))
    promocode_line = ""
    if req.get("promocode"):
        promocode_line = _buy_script_("promocode_line", locale=user_lang.language).format(
            promocode=req["promocode"]
        )
    try:
        await query.bot.send_photo(
            chat_id=req.get("user_id"),
            photo=req.get("photo"),
            caption=_buy_script_("text_payment_sended_accept_admin", locale=user_lang.language).format(
                date=req.get("date", "неизвестно"),
                total_sum=f"{req.get('total_sum', 0):.2f}",
                script=script.get("data", {}).get("name", "скрипт"),
                promocode_line=promocode_line,
            ),
            parse_mode="HTML"
        )
    except TelegramBadRequest:
        pass

    try:
        await query.bot.edit_message_caption(
            chat_id=req.get("wait_payment_chat_id"),
            message_id=req.get("wait_payment_check_msg"),
            caption=_buy_script_("text_payment_already_confirmed"),
            reply_markup=None,
            parse_mode="HTML"
        )
    except TelegramBadRequest:
        pass

    try:
        await query.bot.delete_message(
            chat_id=req.get("user_id"),
            message_id=req.get("buy_script_form_message_id")
        )
    except TelegramBadRequest:
        pass

    try:
        await query.bot.delete_message(chat_id=query.message.chat.id, message_id=req.get("photo_message_id"))
    except TelegramBadRequest:
        pass

    # try:
    #     await query.bot.delete_message(chat_id=query.message.chat.id, message_id=req.get("resend_payment_message_id"))
    # except TelegramBadRequest:
    #     pass


    REQUESTS_BUY_SCRIPT.pop(buy_key)

@router.callback_query(F.data.startswith("reject_payment_admin:"))
async def admin_reject_payment(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    buy_key = query.data.split(":")[1]
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    admin_msg = req.get("admin_messages")

    caption = _buy_script_("text_payment_rejected_admin").format(
        date=req.get("date"),
        total_sum=req.get("total_sum"),
        first_name=req.get("first_name"),
        last_name=req.get("last_name"),
        username=req.get("username"),
        user_id=req.get("user_id"),
    )
    if req.get("promocode"):
        caption = _buy_script_("text_payment_rejected_admin_with_promo").format(
            date=req.get("date"),
            total_sum=req.get("total_sum"),
            promocode=req.get("promocode"),
            first_name=req.get("first_name"),
            last_name=req.get("last_name"),
            username=req.get("username"),
            user_id=req.get("user_id"),
        )

    for admin_id, msg_id in admin_msg.items():
        try:
            await query.bot.edit_message_caption(
                chat_id=admin_id,
                message_id=msg_id,
                caption=caption,
                reply_markup=None,
                parse_mode="HTML"
            )
        except TelegramBadRequest:
            pass

    user_lang = await crud_users.get_user_settings(req.get("user_id"))
    promocode_line = ""
    if req.get("promocode"):
        promocode_line = _buy_script_("promocode_line", locale=user_lang.language).format(
            promocode=req["promocode"]
        )
    await query.bot.send_photo(
        chat_id=req.get("user_id"),
        photo=req.get("photo"),
        caption=_buy_script_("text_payment_sended_rejected_admin").format(
            date=req.get("date"),
            total_sum=f"{req.get('total_sum', 0):.2f}",
            promocode_line=promocode_line,
        ),
        parse_mode="HTML"
    )

    await crud_promocode.deincrement_promocode_usage(code=req.get("promocode"))

    if req.get("wait_payment_check_msg"):
        try:
            await query.bot.edit_message_caption(
                chat_id=req.get("wait_payment_chat_id"),
                message_id=req.get("wait_payment_check_msg"),
                caption=_buy_script_("text_payment_already_rejqcted"),
                reply_markup=None,
                parse_mode="HTML"
            )
        except TelegramBadRequest:
            pass

    if req.get("buy_script_form_message_id"):
        try:
            await query.bot.delete_message(
                chat_id=req.get("user_id"),
                message_id=req.get("buy_script_form_message_id")
            )
        except TelegramBadRequest:
            pass

    if req.get("photo_message_id"):
        try:
            await query.bot.delete_message(
                chat_id=query.message.chat.id,
                message_id=req.get("photo_message_id")
            )
        except TelegramBadRequest:
            pass

    if req.get("resend_payment_message_id"):
        try:
            await query.bot.delete_message(
                chat_id=query.message.chat.id,
                message_id=req.get("resend_payment_message_id")
            )
        except TelegramBadRequest:
            pass

    REQUESTS_BUY_SCRIPT.pop(buy_key)

#
# @router.message(F.text.startswith("/promo"))
# async def generate_promocode(message: types.Message, state: FSMContext):
#     if message.from_user.id not in settings.ADMIN_USER_ID:
#         return
#
#     promo_code = generate_promo_code.generate_promocode()
#     promo = await crud_promocode.create_promocode(
#         code=promo_code,
#         discount=0.5,
#         max_usage=100,
#         valid_from=datetime.now()
#     )
#
#     text = (
#         "✨ <b>Новый промокод успешно создан!</b>\n\n"
#         f"🔑 <b>Код:</b> <code>{promo.code}</code>\n"
#         f"🎁 <b>Скидка:</b> <code>{promo.discount*100}%</code>\n"
#         f"📅 <b>Дата создания:</b> {promo.valid_from.strftime('%d.%m.%Y в %H:%M')}\n"
#         f"👥 <b>Макс. использований:</b> {promo.max_usage}\n"
#         f"✅ <b>Статус:</b> Активен\n\n"
#         "📢 Рассылай пользователям и наслаждайся продажами! 🚀"
#     )
#
#     await message.answer(text, parse_mode="HTML")


@router.message(F.text.startswith("/promo"))
async def generate_promocode(message: types.Message, state: FSMContext):
    if message.from_user.id not in settings.ADMIN_USER_ID:
        return

    parts = message.text.split()

    discount_percent = 50
    max_usage = 100

    try:
        if len(parts) >= 2:
            discount_percent = int(parts[1])
        if len(parts) >= 3:
            max_usage = int(parts[2])
    except ValueError:
        await message.answer(
            "❌ Неверный формат команды\n\n"
            "Используй:\n"
            "<code>/promo</code>\n"
            "<code>/promo 50</code>\n"
            "<code>/promo 50 1</code>",
            parse_mode="HTML"
        )
        return

    if not (1 <= discount_percent <= 100):
        await message.answer("❌ Скидка должна быть от 1 до 100%")
        return

    if max_usage < 1:
        await message.answer("❌ Количество использований должно быть ≥ 1")
        return

    promo_code = generate_promo_code.generate_promocode()

    promo = await crud_promocode.create_promocode(
        code=promo_code,
        discount=discount_percent / 100,
        max_usage=max_usage,
        valid_from=datetime.now()
    )

    text = (
        "✨ <b>Промокод создан</b>\n\n"
        f"🔑 <b>Код:</b> <code>{promo.code}</code>\n"
        f"🎁 <b>Скидка:</b> {discount_percent}%\n"
        f"👥 <b>Использований:</b> {promo.max_usage}\n"
        f"📅 <b>Создан:</b> {promo.valid_from.strftime('%d.%m.%Y %H:%M')}\n"
        f"✅ <b>Статус:</b> Активен"
    )

    await message.answer(text, parse_mode="HTML")