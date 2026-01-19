from aiogram import Router, F, types

from crud import users as crud_users
from api_responses import api_crud

router = Router()


@router.message(F.text.in_(["📂 My scripts", "📂 Мои скрипты", "📂 Mening skriptlarim"]))
async def my_scripts(message: types.Message):
    scripts = await crud_users.get_my_scripts(message.from_user.id)

    if not scripts:
        await message.answer("You don't have any scripts")

    for script in scripts:
        script_data = await api_crud.get_script(script_name=script.script_name)
        change_status = await api_crud.check_change_status_for_users(script_name=script.script_name)
        if not script_data.get('ok'):
            await message.answer(f"Error getting script {script.script_name}: {script_data.get('error')}")
            continue

        await message.answer(
            text=f"Name: {script_data.get('data').get('name')}\n"
                 f"Status: {script_data.get('data').get('status')}\n"
                 f"Max used: {script_data.get('data').get('max_used')}\n"
                 f"Used: {script_data.get('data').get('used')}\n"
                 f"Created at: {script.created_at}\n\n"
                 f"Change status for users: {'Failed - ' + change_status.get('error') if not change_status.get('ok') else 'Success'}"
        )





