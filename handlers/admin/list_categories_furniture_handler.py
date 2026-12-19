from aiogram import Router, F, types
from database.crud import CrudCategory
from keyboards.admin_kb import admin_main_inline_kb

router = Router()

SUBTYPE_LABELS = {
    "country": "Страны (Россия / Турция)",
    "kitchen": "Тип кухни (Прямая / Угловая)",
    "none": "Без подкатегории",
}


@router.callback_query(F.data == "list_categories_furniture")
async def list_categories_furniture_callback(callback_query: types.CallbackQuery) -> None:
    await callback_query.answer()

    crud = CrudCategory()
    all_categories = await crud.get_all_categories()

    lst_categories = [
        (category.name, str(category.id), category.subcategory_type)
        for category in all_categories
    ]

    if not lst_categories:
        await callback_query.message.answer(
            "📭 Пока нет добавленных категорий мебели.",
            reply_markup=admin_main_inline_kb(),
        )
        return

    lines = ["📋 <b>Список всех категорий мебели:</b>\n"]
    for idx, (name, id_, sub_type) in enumerate(lst_categories, start=1):
        sub_label = SUBTYPE_LABELS.get(sub_type, sub_type)
        lines.append(f"{idx}. <b>{name}</b> — ID: <code>{id_}</code>\n    └ Ветвление: <i>{sub_label}</i>")

    text = "\n".join(lines)
    await callback_query.message.answer(text, reply_markup=admin_main_inline_kb())