from datetime import datetime

from models import users

async def get_or_create_user(
    telegram_id: int,
    username: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
) -> tuple[users.User, bool]:
    user, created = await users.User.get_or_create(
        telegram_id=telegram_id,
        defaults={
            "username": username or "",
            "first_name": first_name or "",
            "last_name": last_name or "",
        },
    )

    if not created:
        updates = {}
        if username is not None:
            updates["username"] = username
        if first_name is not None:
            updates["first_name"] = first_name
        if last_name is not None:
            updates["last_name"] = last_name

        for field, value in updates.items():
            setattr(user, field, value)
        if updates:
            await user.save(update_fields=list(updates.keys()))

    return user, created

async def change_role(telegram_id: int, role: users.Permission) -> users.User:
    user = await users.User.get(telegram_id=telegram_id)
    user.role = role
    await user.save()
    return user

async def add_bonus_status(telegram_id: int, bonus_status: int = 1) -> users.User:
    user = await users.User.get(telegram_id=telegram_id)
    user.bonus_status += bonus_status
    await user.save()
    return user

async def reset_bonus_status(telegram_id: int) -> users.User:
    user = await users.User.get(telegram_id=telegram_id)
    user.bonus_status = 0
    await user.save()
    return user

async def get_admins() -> list[users.User]:
    return await users.User.filter(role=users.Permission.Admin).all()

async def add_script(script: str, telegram_id: int, script_type: users.ScriptType) -> users.UserScripts:
    user = await users.User.get(telegram_id=telegram_id)
    script = await users.UserScripts.create(user=user, script_name=script, script_type=script_type)
    await script.save()
    return script

async def get_my_scripts(telegram_id: int) -> list[users.UserScripts]:
    user = await users.User.get(telegram_id=telegram_id)
    scripts = await users.UserScripts.filter(user=user).all()
    return scripts

async def set_language(telegram_id: int, language: str) -> users.UserSettings:
    user, _ = await get_or_create_user(telegram_id=telegram_id)
    settings = await users.UserSettings.get(user=user)
    settings.language = language
    await settings.save()
    return settings

async def get_user_settings(telegram_id: int) -> users.UserSettings:
    user, _ = await get_or_create_user(telegram_id)
    settings = await users.UserSettings.get_or_none(user=user)
    if not settings:
        settings = await users.UserSettings.create(user=user, language="ru", policey_accepted=False)
    return settings

async def update_language(telegram_id: int, language: str) -> users.UserSettings:
    settings = await get_user_settings(telegram_id)
    settings.language = language
    await settings.save(update_fields=["language"])
    return settings

async def get_language(telegram_id: int) -> str:
    settings = await get_user_settings(telegram_id)
    return settings.language or "ru"
