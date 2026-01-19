from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from i18n import _, _buy_script_


def buy_script_inline_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=_("buy_script"),
                    callback_data="buy_script_button",
                ),
            ],
        ],
    )

def cancel_payment_and_activate_promocode_inline_keyboard(buy_key) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
              InlineKeyboardButton(
                  text=_buy_script_("activate_promocode_inlien_button"),
                  callback_data=f"activate_promocode_button:{buy_key}"),
            ],
            [
                InlineKeyboardButton(
                    text=_buy_script_("cancel_payment"),
                    callback_data=f"cancel_payment_button:{buy_key}",
                ),
            ],
        ],
    )

def cancel_payment_inline_keyboard(buy_key):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=_buy_script_("cancel_payment"),
                    callback_data=f"cancel_payment_button:{buy_key}",
                ),
            ],
        ],
    )

def check_payment_button(buy_key) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=_buy_script_("send_check_payment_button"),
                    callback_data=f"check_payment_button:{buy_key}",
                ),
                InlineKeyboardButton(
                    text=_buy_script_("reset_payment_button"),
                    callback_data=f"resend_check_payment_button:{buy_key}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=_buy_script_("check_cancel_payment_button"),
                    callback_data=f"cancel_payment_button:{buy_key}",
                )
            ]
        ],
    )


def admin_confirm_reject_keyboard(key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=_buy_script_("admin_confirm_payment_button"),
                    callback_data=f"confirm_payment_admin:{key}"
                ),
                InlineKeyboardButton(
                    text=_buy_script_("admin_reject_payment_button"),
                    callback_data=f"reject_payment_admin:{key}"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=_buy_script_("admin_rejected_payment_with_message_text_button"),
                    callback_data=f"reject_payment_admin_with_message_text:{key}",
                )
            ]
        ]
    )
