from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from keyboards.admin_kb import admin_main_inline_kb

router = Router()


@router.message(Command("admin_panel"))
async def cmd_admin_panel(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "⚙️ <b>Панель администратора Onda Mebel</b>\n\n"
        "Выберите действие для управления каталогом и заявками:",
        reply_markup=admin_main_inline_kb(),
    )


@router.callback_query(F.data == "open_admin_panel")
async def cb_open_admin_panel(callback: types.CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    await callback.message.answer(
        "⚙️ <b>Панель администратора Onda Mebel</b>\n\n"
        "Выберите действие для управления каталогом и заявками:",
        reply_markup=admin_main_inline_kb(),
    )