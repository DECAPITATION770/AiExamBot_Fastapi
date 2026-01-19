from aiogram import BaseMiddleware
from typing import Callable, Dict, Any, Awaitable
from crud import users as crud_users
from i18n_helper import BothI18nContext

class LangMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Any, Dict[str, Any]], Awaitable[Any]],
        event,
        data: Dict[str, Any]
    ):
        from_user = getattr(event, "from_user", None)
        lang = "ru"
        if from_user:
            try:
                lang = await crud_users.get_language(from_user.id)
            except Exception:
                lang = "ru"

        with BothI18nContext(lang):
            return await handler(event, data)
