from aiogram import Router, F, types


router = Router()


@router.message(F.text.in_(["👥 Referral program", "👥 Referal dasturi", "👥 Реферальная программа"]))
async def bonus(message: types.Message):
    await message.answer("Coming soon")
