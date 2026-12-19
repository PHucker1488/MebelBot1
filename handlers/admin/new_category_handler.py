from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from database.crud import CrudCategory
from keyboards.admin_kb import (
    admin_main_inline_kb,
    cancel_reply_kb,
    category_type_reply_kb,
    skip_or_cancel_reply_kb,
)
from state.fsm_states import NewCategoryStates

router = Router()

TYPE_MAPPING = {
    "🌍 Страны (Россия / Турция)": "country",
    "🍳 Тип кухни (Прямая / Угловая)": "kitchen",
    "📦 Без подкатегории": "none",
}


@router.message(NewCategoryStates.name, F.text == "❌ Отмена")
@router.message(NewCategoryStates.subcategory_type, F.text == "❌ Отмена")
@router.message(NewCategoryStates.description, F.text == "❌ Отмена")
async def cancel_new_category(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Добавление категории отменено.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Панель администратора:", reply_markup=admin_main_inline_kb())


@router.callback_query(F.data == "admin_add_category")
async def start_add_category(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await state.set_state(NewCategoryStates.name)
    await callback.message.answer(
        "➕ <b>Добавление новой категории</b>\n\n"
        "<b>Шаг 1 из 3:</b> Введите название новой категории (например: <code>🛋 Диваны</code>):",
        reply_markup=cancel_reply_kb(),
    )


@router.message(NewCategoryStates.name)
async def process_category_name(message: types.Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip():
        await message.answer("⚠️ Пожалуйста, введите текстовое название категории.")
        return

    name = message.text.strip()
    if len(name) > 100:
        await message.answer("⚠️ Название слишком длинное (максимум 100 символов). Введите короче:")
        return

    await state.update_data(name=name)
    await state.set_state(NewCategoryStates.subcategory_type)
    await message.answer(
        f"✅ Название принято: <b>{name}</b>\n\n"
        "<b>Шаг 2 из 3:</b> Выберите тип навигации (подкатегорий) с клавиатуры ниже:",
        reply_markup=category_type_reply_kb(),
    )


@router.message(NewCategoryStates.subcategory_type)
async def process_category_type(message: types.Message, state: FSMContext) -> None:
    if not message.text or message.text.strip() not in TYPE_MAPPING:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Принимаются только варианты с кнопок клавиатуры ниже:",
            reply_markup=category_type_reply_kb(),
        )
        return

    sub_type = TYPE_MAPPING[message.text.strip()]
    await state.update_data(subcategory_type=sub_type)
    await state.set_state(NewCategoryStates.description)
    await message.answer(
        "<b>Шаг 3 из 3:</b> Введите краткое описание категории или нажмите <b>«⏭ Пропустить»</b>:",
        reply_markup=skip_or_cancel_reply_kb(),
    )


@router.message(NewCategoryStates.description)
async def process_category_description(message: types.Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer("⚠️ Отправьте текстовое описание или нажмите «⏭ Пропустить».")
        return

    description = None if message.text.strip() == "⏭ Пропустить" else message.text.strip()
    data = await state.get_data()
    name = data["name"]
    sub_type = data["subcategory_type"]

    crud = CrudCategory()
    created = await crud.create_category(
        name=name,
        subcategory_type=sub_type,
        description=description,
    )

    await state.clear()
    await message.answer("Обработка завершена.", reply_markup=ReplyKeyboardRemove())

    if created is None:
        await message.answer(
            f"⚠️ Категория <b>«{name}»</b> уже существует в базе данных!",
            reply_markup=admin_main_inline_kb(),
        )
        return

    await message.answer(
        f"✅ Категория <b>«{created.name}»</b> успешно создана и добавлена в меню бота!",
        reply_markup=admin_main_inline_kb(),
    )