from i18n import i18n_bot, i18n_buy_script, i18n_select_language

class BothI18nContext:
    def __init__(self, locale: str):
        self.locale = locale
        self._ctxs = []

    def __enter__(self):
        ctxs = [
            i18n_bot.context(),
            i18n_bot.use_locale(self.locale),
            i18n_buy_script.context(),
            i18n_buy_script.use_locale(self.locale),
            i18n_select_language.context(),
            i18n_select_language.use_locale(self.locale),
        ]
        self._ctxs = ctxs
        for c in self._ctxs:
            c.__enter__()
        return self

    def __exit__(self, exc_type, exc, tb):
        for c in reversed(self._ctxs):
            try:
                c.__exit__(exc_type, exc, tb)
            except Exception:
                pass

def set_lang(locale: str):
    i18n_bot.current_locale = locale
    i18n_buy_script.current_locale = locale
    i18n_select_language.current_locale = locale
