import uuid
from datetime import datetime
import asyncio

from aiogram import Router, F, types
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import StateFilter

from crud import users as crud_users
from crud import promocode as crud_promocode
from states.user import BuyScriptState, PromoCodeState
from i18n import _buy_script_, _
from keyboards.inline import buy_script_inline_keyboard
from core.configs import settings
from utils.generate_key import generate_short_key

router = Router()

REQUESTS_BUY_SCRIPT: dict = {}


@router.message(F.text.in_(["🛒 Купить скрипт", "🛒 Buy script", "🛒 Skript sotib olish"]), StateFilter("*"))
async def buy_script(message: Message, state: FSMContext):
    await message.answer(
        text=_("buy-script-solution-text"),
        parse_mode="HTML",
        reply_markup=buy_script_inline_keyboard.buy_script_inline_keyboard(),
    )

@router.callback_query(F.data == "buy_script_button", StateFilter("*"))
async def buy_script_callback(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    data = await state.get_data()
    buy_key = data.get("buy_key")
    req = REQUESTS_BUY_SCRIPT.get(buy_key)
    if req:
        buy_script_form_message_id = req.get("buy_script_form_message_id", None)
        wait_payment_check_msg = req.get("wait_payment_check_msg", None)
        warning_message_id = req.get("warning_message_id", None)
        write_the_promocode_to_activate_it_message_id = req.get("write_the_promocode_to_activate_it_message_id", None)
    
        if buy_script_form_message_id:
            try:
                await query.bot.delete_message(chat_id=query.message.chat.id, message_id=buy_script_form_message_id)
            except TelegramBadRequest:
                pass
    
        if wait_payment_check_msg:
            try:
                await query.bot.delete_message(chat_id=query.message.chat.id, message_id=wait_payment_check_msg)
            except TelegramBadRequest:
                pass
    
        if warning_message_id:
            try:
                await query.bot.delete_message(chat_id=query.message.chat.id, message_id=warning_message_id)
            except TelegramBadRequest:
                pass

        if write_the_promocode_to_activate_it_message_id:
            try:
                await query.bot.delete_message(chat_id=query.message.chat.id, message_id=write_the_promocode_to_activate_it_message_id)
            except TelegramBadRequest:
                pass
    
    #############
    #############
    #############
    total_sum = 400_000
    #############
    #############
    #############

    _key = generate_short_key(25)
    text = _buy_script_("buy-script-price-solution-text").format(
        referral_note=total_sum,
        owner="John Doe",
        card="9860 8100 4114 1232",
    )
    buy_script_form_message = await query.message.answer(text, parse_mode="HTML", reply_markup=buy_script_inline_keyboard.cancel_payment_and_activate_promocode_inline_keyboard(_key))

    REQUESTS_BUY_SCRIPT[_key] = {
        "user_id": query.from_user.id,
        "username": query.from_user.username,
        "first_name": query.from_user.first_name,
        "last_name": query.from_user.last_name,

        "buy_script_form_message_id": buy_script_form_message.message_id,
        "total_sum": total_sum,
    }
    await state.update_data(buy_key=_key)
    await state.set_state(BuyScriptState.image)

@router.callback_query(F.data.startswith("activate_promocode_button:"), StateFilter("*"))
async def activate_promocode_callback(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    buy_key = query.data.split(":", 1)[1]
    write_the_promocode_to_activate_it_message_id = await query.message.answer(_buy_script_("write_the_promocode_to_activate_it"))
    REQUESTS_BUY_SCRIPT[buy_key]["write_the_promocode_to_activate_it_message_id"] = write_the_promocode_to_activate_it_message_id.message_id
    await state.set_state(PromoCodeState.promo_code)


@router.message(PromoCodeState.promo_code, F.text)
async def check_promocode(message: types.Message, state: FSMContext):
    data = await state.get_data()
    buy_key = data.get("buy_key")
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    buy_script_form_message_id = req.get("buy_script_form_message_id", None)
    total_sum = req.get("total_sum")

    user_promocode = message

    get_valid_promocode = await crud_promocode.get_valid_promocode(user_promocode.text)

    if not get_valid_promocode:
        error_msg = await message.answer(
            f"🚫ПРОМОКОД НЕ НАЙДЕН\n\n"
            f"Нихуя нет такого промокода, братан 😏\n"
            f"Проверь написание или плати полную цену.",
            parse_mode="HTML"
        )

        await message.delete()

        promo_msg_id = req.get("write_the_promocode_to_activate_it_message_id")
        if promo_msg_id:
            try:
                await message.bot.delete_message(message.chat.id, promo_msg_id)
            except:
                pass

        await asyncio.sleep(2)
        try:
            await error_msg.delete()
        except:
            pass

        await state.set_state(BuyScriptState.image)
        return

    ok_msg_id = await message.answer(
        "Успешная активация))"
    )

    REQUESTS_BUY_SCRIPT[buy_key]["promocode"] = get_valid_promocode.code
    await state.clear()

    await crud_promocode.increment_promocode_usage(get_valid_promocode.code)

    total_sum = total_sum*(1-get_valid_promocode.discount)
    REQUESTS_BUY_SCRIPT[buy_key]["total_sum"] = total_sum

    text = _buy_script_("buy-script-price-solution-text-with-promo").format(
            total_sum=f"{total_sum:.2f}",
            promo_code=get_valid_promocode.code,
            discount_percent=int(get_valid_promocode.discount * 100),
            owner="John Doe",
            card="9860 8100 4114 1232",
        )

    await message.bot.delete_message(chat_id=message.chat.id, message_id=req.get("write_the_promocode_to_activate_it_message_id"))
    await message.bot.delete_message(chat_id=message.chat.id, message_id=user_promocode.message_id)
    await message.bot.edit_message_text(chat_id=message.chat.id, message_id=buy_script_form_message_id, text=text, parse_mode="HTML", reply_markup=buy_script_inline_keyboard.cancel_payment_inline_keyboard(buy_key))
    await state.update_data(buy_key=buy_key)
    await state.set_state(BuyScriptState.image)

    await asyncio.sleep(2)
    try:
        await ok_msg_id.delete()
    except:
        pass

@router.message(PromoCodeState.promo_code)
async def promo_invalid_input(message: types.Message):
    warn_msg = await message.answer(
        "❌ Промокод нужно отправить <b>текстом</b>.\n\n"
        "Пример:\n<code>PROMO2025</code>",
        parse_mode="HTML"
    )

    await asyncio.sleep(2)
    await warn_msg.delete()
    await message.delete()



@router.message(BuyScriptState.image)
async def check_transaction_before_send_image(message: types.Message, state: FSMContext):
    data = await state.get_data()
    buy_key = data.get("buy_key")
    warning_message_id = REQUESTS_BUY_SCRIPT[buy_key].get("warning_message_id", None)

    buy_script_form_message_id = REQUESTS_BUY_SCRIPT[buy_key].get("buy_script_form_message_id", None)
    resend_payment_message_id = REQUESTS_BUY_SCRIPT[buy_key].get("resend_payment_message_id", None)
    promocode = REQUESTS_BUY_SCRIPT[buy_key].get("promocode", None)
    if buy_script_form_message_id:
        try:
            await message.bot.edit_message_reply_markup(chat_id=message.chat.id, message_id=buy_script_form_message_id, reply_markup=None)
        except TelegramBadRequest:
            pass
    if not message.photo:
        try:
            await message.delete()
        except TelegramBadRequest:
            pass

        if warning_message_id:
            try:
                await message.bot.delete_message(
                    chat_id=message.chat.id,
                    message_id=warning_message_id,
                )
            except TelegramBadRequest:
                pass

        if promocode:
            warning_message = await message.answer(
                "Пожалуйста, отправьте фотографию, а не что-то рандомное.",
                reply_markup=buy_script_inline_keyboard.cancel_payment_inline_keyboard(buy_key)
            )
        else:
            warning_message = await message.answer(
                "Пожалуйста, отправьте фотографию, а не что-то рандомное.",
                reply_markup=buy_script_inline_keyboard.cancel_payment_and_activate_promocode_inline_keyboard(buy_key)
            )
        # await state.update_data(warning_message_id=warning_message.message_id)
        if resend_payment_message_id:
            try:
                await message.bot.delete_message(
                    chat_id=message.chat.id,
                    message_id=resend_payment_message_id,
                )
            except TelegramBadRequest:
                pass

        REQUESTS_BUY_SCRIPT[buy_key]["warning_message_id"] = warning_message.message_id
        return
    await state.clear()

    photo = message.photo[-1]
    photo_file_id = photo.file_id
    photo_message_id = message.message_id

    if warning_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=warning_message_id,
            )
        except TelegramBadRequest:
            pass

    wait_payment_check_msg = await message.answer_photo(
        photo=photo_file_id,
        reply_markup=buy_script_inline_keyboard.check_payment_button(buy_key)
    )

    try:
        await message.bot.delete_message(chat_id=message.chat.id, message_id=photo_message_id)
    except TelegramBadRequest:
        pass

    if resend_payment_message_id:
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=resend_payment_message_id)
        except TelegramBadRequest:
            pass

    REQUESTS_BUY_SCRIPT[buy_key]["photo"] = photo_file_id
    REQUESTS_BUY_SCRIPT[buy_key]["wait_payment_check_msg"] = wait_payment_check_msg.message_id
    REQUESTS_BUY_SCRIPT[buy_key]["wait_payment_chat_id"] = wait_payment_check_msg.chat.id
    REQUESTS_BUY_SCRIPT[buy_key]["photo_message_id"] = photo_message_id


@router.callback_query(F.data.startswith("check_payment_button:"), StateFilter("*"))
async def check_payment_callback(query: types.CallbackQuery, state: FSMContext):
    await query.answer()
    buy_key = query.data.split(":", 1)[1]
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    if not req:
        await query.message.answer("Запрос не найден или устарел.")
        return

    photo_file_id = req.get("photo")
    total_sum = req.get("total_sum")
    wait_payment_message_id = req.get("wait_payment_check_msg") or query.message.message_id
    wait_payment_chat_id = req.get("wait_payment_chat_id") or query.message.chat.id

    try:
        await query.bot.edit_message_caption(
            chat_id=wait_payment_chat_id,
            message_id=wait_payment_message_id,
            caption=_buy_script_("text_payment_sended"),
            reply_markup=None,
            parse_mode="HTML"
        )
    except TelegramBadRequest:
        try:
            await query.message.answer("Платеж отмечен, но не удалось обновить превью сообщения (Telegram отказал).")
        except TelegramBadRequest:
            pass

    if req.get("promocode"):
        caption_key = "wait_for_admins_check_buy_with_promo"
        extra_format = {"promocode": req["promocode"]}
    else:
        caption_key = "wait_for_admins_check_buy"
        extra_format = {}
    base_format = {
        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "total_sum": f"{total_sum:.2f}",
        "first_name": query.from_user.first_name or "",
        "last_name": query.from_user.last_name or "",
        "username": f'@{query.from_user.username}' if query.from_user.username else "—",
        "user_id": query.from_user.id,
    }
    format_kwargs = {**base_format, **extra_format}
    caption = _buy_script_(caption_key).format(**format_kwargs)
    admin_messages = {}

    for admin in settings.ADMIN_USER_ID:
        try:
            sent = await query.bot.send_photo(
                chat_id=admin,
                photo=photo_file_id,
                caption=caption,
                parse_mode="HTML",
                reply_markup=buy_script_inline_keyboard.admin_confirm_reject_keyboard(buy_key)
            )
            admin_messages[admin] = sent.message_id

        except TelegramBadRequest as e:
            print(f"Ошибка при отправке админу {admin} с клавиатурой: {e}")

            try:
                sent = await query.bot.send_photo(
                    chat_id=admin,
                    photo=photo_file_id,
                    caption=caption + "\n\n⚠️ <i>Клавиатура не отобразилась из-за ошибки</i>",
                    parse_mode="HTML",
                )
                admin_messages[admin] = sent.message_id
            except Exception as e2:
                print(f"Не удалось отправить админу {admin} даже без клавиатуры: {e2}")
    #     kb = buy_script_inline_keyboard.admin_confirm_reject_keyboard(buy_key)
    #     try:
    #         sent = await query.bot.send_photo(
    #             chat_id=admin,
    #             photo=photo_file_id,
    #             caption=_buy_script_("wait_for_admins_check_buy").format(
    #                 date=datetime.now().strftime("%d.%m.%Y %H:%M"),
    #                 total_sum=total_sum,
    #                 first_name=query.from_user.first_name,
    #                 last_name=query.from_user.last_name,
    #                 username=f'@{query.from_user.username}' if query.from_user.username else "",
    #                 user_id=query.from_user.id,
    #             ),
    #             reply_markup=kb
    #         )
    #         admin_messages[admin] = sent.message_id
    #     except TelegramBadRequest as e:
    #         print(f"TelegramBadRequest when sending to admin {admin}: {e}. reply_markup: {repr(kb)}")
    #         try:
    #             sent = await query.bot.send_photo(
    #                 chat_id=admin,
    #                 photo=photo_file_id,
    #                 caption=_buy_script_("wait_for_admins_check_buy").format(
    #                     date=datetime.now().strftime("%d.%m.%Y %H:%M"),
    #                     total_sum=total_sum,
    #                     first_name=query.from_user.first_name,
    #                     last_name=query.from_user.last_name,
    #                     username=f'@{query.from_user.username}' if query.from_user.username else "",
    #                     user_id=query.from_user.id,
    #                 ),
    #                 reply_markup=None
    #             )
    #             admin_messages[admin] = sent.message_id
    #         except TelegramBadRequest as e2:
    #             print(f"Failed to send even without keyboard to admin {admin}: {e2}")

    REQUESTS_BUY_SCRIPT[buy_key]["admin_messages"] = admin_messages
    REQUESTS_BUY_SCRIPT[buy_key]["date"] = datetime.now().strftime("%d.%m.%Y %H:%M")
    await state.clear()


@router.callback_query(F.data.startswith("resend_check_payment_button:"), StateFilter("*"))
async def resend_check_payment_callback(query: types.CallbackQuery, state: FSMContext):
    buy_key = query.data.split(":", 1)[1]
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    if not req:
        await query.message.answer("Запрос не найден или устарел.")
        return

    photo_message_id = req.get("photo_message_id")
    wait_payment_message_id = req.get("wait_payment_check_msg") or query.message.message_id
    wait_payment_chat_id = req.get("wait_payment_chat_id") or query.message.chat.id
    resend_payment_message_id = req.get("resend_payment_message_id", None)

    if resend_payment_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=resend_payment_message_id)
        except TelegramBadRequest:
            pass

    try:
        await query.bot.delete_message(
            chat_id=wait_payment_chat_id,
            message_id=wait_payment_message_id,
        )
    except TelegramBadRequest:
        try:
            await query.message.answer("Не удалось обновить сообщение (ошибка Telegram).")
        except TelegramBadRequest:
            pass

    resend_payment_message = await query.bot.send_message(
        chat_id=query.message.chat.id,
        text=_buy_script_("payment_resend_initiated"),
    )

    REQUESTS_BUY_SCRIPT[buy_key]["resend_payment_message_id"] = resend_payment_message.message_id
    await state.update_data(buy_key=buy_key)
    await state.set_state(BuyScriptState.image)

@router.callback_query(F.data.startswith("cancel_payment_button:"), StateFilter("*"))
async def cancel_payment_callback(query: types.CallbackQuery, state: FSMContext):
    buy_key = query.data.split(":", 1)[1]
    req = REQUESTS_BUY_SCRIPT.get(buy_key)

    buy_script_form_message_id = req.get("buy_script_form_message_id", None)
    wait_payment_check_msg = req.get("wait_payment_check_msg", None)
    warning_message_id = req.get("warning_message_id", None)
    photo_message_id = req.get("photo_message_id", None)
    resend_payment_message_id = req.get("resend_payment_message_id", None)
    write_the_promocode_to_activate_it_message_id = req.get("write_the_promocode_to_activate_it_message_id", None)
    promocode = req.get("promocode", None)

    if write_the_promocode_to_activate_it_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=write_the_promocode_to_activate_it_message_id)
        except TelegramBadRequest:
            pass

    if buy_script_form_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=buy_script_form_message_id)
        except TelegramBadRequest:
            pass

    if wait_payment_check_msg:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=wait_payment_check_msg)
        except TelegramBadRequest:
            pass

    if warning_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=warning_message_id)
        except TelegramBadRequest:
            pass

    if photo_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=photo_message_id)
        except TelegramBadRequest:
            pass

    if resend_payment_message_id:
        try:
            await query.bot.delete_message(chat_id=query.message.chat.id, message_id=resend_payment_message_id)
        except TelegramBadRequest:
            pass
    try:
        await query.bot.send_photo(chat_id=query.message.chat.id, photo=req.get("photo"), caption=_buy_script_("payment_cancelled_from_user"))
    except:
        pass

    if promocode:
        try:
            await crud_promocode.deincrement_promocode_usage(promocode)
        except:
            pass
    await state.clear()


