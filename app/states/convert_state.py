from aiogram.fsm.state import State, StatesGroup

class ConvertState(StatesGroup):
    waiting_for_image = State()
    choosing_mode = State()
    processing = State()
