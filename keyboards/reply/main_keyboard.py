from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from i18n import _


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=_("buy_script")),
                KeyboardButton(text=_("my_scripts")),
            ],
            [
                KeyboardButton(text=_("help_btn")),
                KeyboardButton(text=_("referral_program")),
            ],
            [
                KeyboardButton(text=_("bonus"))
            ]
        ],
        resize_keyboard=True,
    )
