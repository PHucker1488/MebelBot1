from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.crud import CrudFurniture
from keyboards.admin_kb import admin_main_inline_kb

router = Router()


@router.callback_query(F.data == "admin_delete_furniture_menu")
async def show_delete_furniture_menu(callback: types.CallbackQuery) -> None:
    await callback.answer()
    crud = CrudFurniture()
    items = await crud.get_all_furniture()

    if not items:
        await callback.message.answer(
            "📭 В каталоге пока нет товаров.",
            reply_markup=admin_main_inline_kb(),
        )
        return

    rows = []
    for item in items[:30]:
        short_desc = item.description.replace("\n", " ")[:32]
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"🗑 #{item.id} | {item.category_name}: {short_desc}...",
                    callback_data=f"del_furn:{item.id}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="open_admin_panel")])

    await callback.message.answer(
        "🗑 <b>Выберите товар для удаления из каталога:</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


@router.callback_query(F.data.startswith("del_furn:"))
async def execute_delete_furniture(callback: types.CallbackQuery) -> None:
    furniture_id = int(callback.data.split(":")[1])
    crud = CrudFurniture()
    deleted = await crud.delete_furniture(furniture_id)
    await callback.answer("Товар удалён" if deleted else "Ошибка удаления")
    await callback.message.answer(
        f"✅ Товар #{furniture_id} удалён из каталога." if deleted else "❌ Не удалось удалить товар.",
        reply_markup=admin_main_inline_kb(),
    )