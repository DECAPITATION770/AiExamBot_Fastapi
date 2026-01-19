from aiogram.fsm.state import StatesGroup, State

class BuyScriptState(StatesGroup):
    image = State()

class PromoCodeState(StatesGroup):
    promo_code = State()