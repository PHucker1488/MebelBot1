from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.crud import CrudCategory
from keyboards.admin_kb import admin_main_inline_kb

router = Router()


@router.callback_query(F.data == "admin_delete_category_menu")
async def show_delete_category_menu(callback: types.CallbackQuery) -> None:
    await callback.answer()
    crud = CrudCategory()
    categories = await crud.get_all_categories()

    if not categories:
        await callback.message.answer(
            "📭 Категорий для удаления нет.",
            reply_markup=admin_main_inline_kb(),
        )
        return

    rows = [
        [
            InlineKeyboardButton(
                text=f"🗑 {cat.name}",
                callback_data=f"del_cat:{cat.id}",
            )
        ]
        for cat in categories
    ]
    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="open_admin_panel")])

    await callback.message.answer(
        "⚠️ <b>Выберите категорию для удаления</b>\n"
        "<i>Внимание: все товары внутри выбранной категории также будут удалены!</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


@router.callback_query(F.data.startswith("del_cat:"))
async def execute_delete_category(callback: types.CallbackQuery) -> None:
    category_id = int(callback.data.split(":")[1])
    crud = CrudCategory()
    deleted = await crud.delete_category(category_id)
    await callback.answer("Категория удалена" if deleted else "Ошибка удаления")
    await callback.message.answer(
        "✅ Категория и связанные товары удалены." if deleted else "❌ Не удалось удалить категорию.",
        reply_markup=admin_main_inline_kb(),
    )