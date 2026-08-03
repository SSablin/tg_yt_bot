from aiogram.fsm.state import State, StatesGroup


class Search(StatesGroup):
    waiting_for_query = State()
