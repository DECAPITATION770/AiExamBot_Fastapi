from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def choose_language_inline():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇬🇧 English", callback_data="choose_language:en"),
            ],
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="choose_language:ru"),
            ],
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="choose_language:uz")
            ]
        ]
    )