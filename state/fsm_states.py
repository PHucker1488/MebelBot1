from aiogram.fsm.state import State, StatesGroup


class NewCategoryStates(StatesGroup):
    name = State()
    subcategory_type = State()
    description = State()


class NewFurnitureStates(StatesGroup):
    category = State()
    kitchen_type = State()
    country_origin = State()
    description = State()
    photos = State()


class CooperationStates(StatesGroup):
    full_name = State()
    phone = State()
    message = State()