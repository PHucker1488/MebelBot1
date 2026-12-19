from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder


def make_row_keyboard(items: list[str], add_cancel: bool = True) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for item in items:
        builder.add(KeyboardButton(text=item))
    builder.adjust(2)
    if add_cancel:
        builder.row(KeyboardButton(text="❌ Отмена"))
    return builder.as_markup(resize_keyboard=True)


def make_row_keyboards(items: list[str], add_cancel: bool = True) -> ReplyKeyboardMarkup:
    return make_row_keyboard(items=items, add_cancel=add_cancel)