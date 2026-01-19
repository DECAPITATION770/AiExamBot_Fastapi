from aiogram.utils.i18n import I18n

i18n_bot = I18n(path="locales", default_locale="en", domain="bot")
i18n_buy_script = I18n(path="locales", default_locale="en", domain="buy_script")
i18n_select_language = I18n(path="locales", default_locale="en", domain="set_language")

_ = i18n_bot.gettext
_buy_script_ = i18n_buy_script.gettext
_select_language_ = i18n_select_language.gettext

def set_lang(lang: str):
    i18n_bot.current_locale = lang
    i18n_buy_script.current_locale = lang
    i18n_select_language.current_locale = lang