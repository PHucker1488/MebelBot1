from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from database.crud import CrudCategory, CrudFurniture
from keyboards.admin_kb import (
    admin_main_inline_kb,
    cancel_reply_kb,
    country_subcategory_kb,
    kitchen_subcategory_kb,
    photos_upload_kb,
)
from keyboards.builders import make_row_keyboard, make_row_keyboards
from state.fsm_states import NewFurnitureStates

router = Router()

MAX_PHOTOS = 10


@router.message(NewFurnitureStates.category, F.text == "❌ Отмена")
@router.message(NewFurnitureStates.kitchen_type, F.text == "❌ Отмена")
@router.message(NewFurnitureStates.country_origin, F.text == "❌ Отмена")
@router.message(NewFurnitureStates.description, F.text == "❌ Отмена")
@router.message(NewFurnitureStates.photos, F.text == "❌ Отмена")
async def cancel_new_furniture(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Добавление мебели отменено.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Панель администратора:", reply_markup=admin_main_inline_kb())


@router.callback_query(F.data == "admin_add_furniture")
async def start_add_furniture(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()

    crud = CrudCategory()
    get_categories = await crud.get_all_categories()
    categories = [category_item.name for category_item in get_categories]

    if not categories:
        await callback.message.answer(
            "⚠️ Список категорий пуст. Сначала добавьте хотя бы одну категорию!",
            reply_markup=admin_main_inline_kb(),
        )
        return

    await state.set_state(NewFurnitureStates.category)
    await callback.message.answer(
        "🪑 <b>Добавление новой мебели</b>\n\n"
        "<b>Шаг 1 из 5:</b> Выберите категорию из активного списка ниже:",
        reply_markup=make_row_keyboard(categories),
    )


@router.message(NewFurnitureStates.category)
async def get_category(message: types.Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите категорию из предложенного списка."
        )
        return

    category_name = message.text.strip()
    if not category_name:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите категорию из предложенного списка."
        )
        return

    crud = CrudCategory()
    category_obj = await crud.get_category_by_name(category_name)
    if not category_obj:
        all_cats = [c.name for c in await crud.get_all_categories()]
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Такой категории нет. Выберите вариант с клавиатуры:",
            reply_markup=make_row_keyboard(all_cats),
        )
        return

    await state.update_data(category_name=category_name)

    if "кухонная" in category_name.lower() or category_obj.subcategory_type == "kitchen":
        text = (
            f"📁 <b>Категория выбрана:</b> {category_name}\n\n"
            f"🔢 <b>Шаг 2 из 5:</b> Тип кухни\n\n"
            f"Теперь выберите <b>тип кухни</b> из списка ниже:"
        )
        await message.answer(text, reply_markup=make_row_keyboards(kitchen_subcategory_kb))
        await state.set_state(NewFurnitureStates.kitchen_type)
    elif category_obj.subcategory_type == "country":
        text = (
            f"📁 <b>Категория выбрана:</b> {category_name}\n\n"
            f"🔢 <b>Шаг 2 из 5:</b> Страна происхождения\n\n"
            f"Теперь выберите <b>страну производства</b> из списка ниже:"
        )
        await message.answer(text, reply_markup=make_row_keyboards(country_subcategory_kb))
        await state.set_state(NewFurnitureStates.country_origin)
    else:
        await state.update_data(country_origin="🇷🇺 Россия", kitchen_type=None)
        await state.set_state(NewFurnitureStates.description)
        await message.answer(
            f"📁 <b>Категория выбрана:</b> {category_name}\n\n"
            f"🔢 <b>Шаг 3 из 5:</b> Описание товара\n\n"
            "Введите подробное описание мебели (название, размеры, материалы, цвет, цену):",
            reply_markup=cancel_reply_kb(),
        )


@router.message(NewFurnitureStates.kitchen_type)
async def get_kitchen_type(message: types.Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите тип кухни из предложенного списка."
        )
        return

    kitchen_type = message.text.strip()
    if kitchen_type not in kitchen_subcategory_kb:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите тип кухни из предложенного списка.",
            reply_markup=make_row_keyboards(kitchen_subcategory_kb),
        )
        return

    await state.update_data(kitchen_type=kitchen_type)
    await state.update_data(country_origin="🇷🇺 Россия")
    await state.set_state(NewFurnitureStates.description)
    await message.answer(
        f"✅ Тип кухни: <b>{kitchen_type}</b> (страна по умолчанию: 🇷🇺 Россия)\n\n"
        f"🔢 <b>Шаг 3 из 5:</b> Описание товара\n\n"
        "Введите подробное описание мебели (название, размеры, материалы, цвет, цену):",
        reply_markup=cancel_reply_kb(),
    )


@router.message(NewFurnitureStates.country_origin)
async def get_country_origin(message: types.Message, state: FSMContext) -> None:
    if not message.text:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите страну из предложенного списка."
        )
        return

    country_origin = message.text.strip()
    if country_origin not in country_subcategory_kb:
        await message.answer(
            "⚠️ <b>Ошибка выбора</b>\n\n"
            "Пожалуйста, выберите страну из предложенного списка.",
            reply_markup=make_row_keyboards(country_subcategory_kb),
        )
        return

    await state.update_data(country_origin=country_origin, kitchen_type=None)
    await state.set_state(NewFurnitureStates.description)
    await message.answer(
        f"✅ Страна производства: <b>{country_origin}</b>\n\n"
        f"🔢 <b>Шаг 3 из 5:</b> Описание товара\n\n"
        "Введите подробное описание мебели (название, размеры, материалы, цвет, цену):",
        reply_markup=cancel_reply_kb(),
    )


@router.message(NewFurnitureStates.description)
async def get_furniture_description(message: types.Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip():
        await message.answer("⚠️ Пожалуйста, введите текстовое описание товара.")
        return

    await state.update_data(description=message.text.strip(), photos=[])
    await state.set_state(NewFurnitureStates.photos)
    await message.answer(
        "🔢 <b>Шаг 4 из 5:</b> Загрузка фотографий\n\n"
        "Отправьте от <b>1 до 10 фотографий</b> товара (можно по одной или альбомом).\n"
        "После загрузки всех фото нажмите кнопку <b>«✅ Готово (Сохранить товар)»</b>.",
        reply_markup=photos_upload_kb(),
    )


@router.message(NewFurnitureStates.photos, F.photo)
async def collect_furniture_photo(message: types.Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos: list[str] = data.get("photos", [])

    if len(photos) >= MAX_PHOTOS:
        await message.answer(
            f"⚠️ Достигнут лимит в <b>{MAX_PHOTOS} фотографий</b>.\n"
            "Нажмите <b>«✅ Готово (Сохранить товар)»</b>.",
            reply_markup=photos_upload_kb(),
        )
        return

    best_photo_file_id = message.photo[-1].file_id
    photos.append(best_photo_file_id)
    await state.update_data(photos=photos)

    await message.answer(
        f"📸 Фото добавлено ({len(photos)}/{MAX_PHOTOS}).\n"
        "Отправьте ещё фото или нажмите <b>«✅ Готово (Сохранить товар)»</b>.",
        reply_markup=photos_upload_kb(),
    )


@router.message(NewFurnitureStates.photos, F.text == "✅ Готово (Сохранить товар)")
async def save_new_furniture(message: types.Message, state: FSMContext) -> None:
    data = await state.get_data()
    photos: list[str] = data.get("photos", [])

    if not photos:
        await message.answer(
            "⚠️ <b>Не загружено ни одной фотографии!</b>\n"
            "Без хотя бы 1 фото процесс не продолжается. Отправьте фото товара:",
            reply_markup=photos_upload_kb(),
        )
        return

    crud = CrudFurniture()
    created = await crud.add_furniture(
        category_name=data["category_name"],
        description=data["description"],
        country_origin=data.get("country_origin", "🇷🇺 Россия"),
        photo_file_ids=photos,
        kitchen_type=data.get("kitchen_type"),
    )

    await state.clear()
    await message.answer("Сохранение завершено.", reply_markup=ReplyKeyboardRemove())

    if not created:
        await message.answer(
            "❌ Произошла ошибка при сохранении товара в базу данных.",
            reply_markup=admin_main_inline_kb(),
        )
        return

    await message.answer(
        f"✅ <b>Товар успешно добавлен в каталог!</b>\n\n"
        f"📁 Категория: <b>{created.category_name}</b>\n"
        f"🌍 Страна: <b>{created.country_origin}</b>\n"
        f"🖼 Загружено фото: <b>{len(photos)} шт.</b>",
        reply_markup=admin_main_inline_kb(),
    )


@router.message(NewFurnitureStates.photos)
async def invalid_photo_step_input(message: types.Message) -> None:
    await message.answer(
        "⚠️ Отправьте именно <b>фотографию</b> (не документом) или нажмите <b>«✅ Готово (Сохранить товар)»</b>.",
        reply_markup=photos_upload_kb(),
    )