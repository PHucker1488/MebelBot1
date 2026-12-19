from aiogram import Router, F, types
from aiogram.types import InputMediaPhoto
from config import config
from database.crud import CrudCategory, CrudFurniture
from keyboards.user_kb import (
    back_to_main_inline_kb,
    country_filter_inline_kb,
    kitchen_filter_inline_kb,
    product_navigation_inline_kb,
)

router = Router()

COUNTRY_CODE_MAP = {
    "ru": "🇷🇺 Россия",
    "tr": "🇹🇷 Турция",
}

KITCHEN_CODE_MAP = {
    "straight": "🔪 Прямая",
    "corner": "📐 Угловая",
}


def format_furniture_card(item, index: int, total: int) -> str:
    date_str = item.created_at.strftime("%d.%m.%Y") if item.created_at else ""
    lines = [
        f"🏷 <b>{item.category_name}</b>\n",
        f"{item.description}\n",
    ]
    if item.kitchen_type:
        lines.append(f"🍳 Тип кухни: <b>{item.kitchen_type}</b>")
    lines.append(f"🌍 Страна производства: <b>{item.country_origin}</b>")
    if date_str:
        lines.append(f"📅 Дата добавления: <code>{date_str}</code>")

    lines.append(
        f"\n📞 <b>Для заказа этой мебели:</b>\n"
        f"• WhatsApp: <a href='{config.whatsapp_url}'>Написать в WhatsApp</a>\n"
        f"• Telegram: <a href='{config.telegram_manager_url}'>Написать менеджеру</a>\n\n"
        f"📸 Подписывайтесь на нас в Instagram:\n"
        f"<a href='{config.instagram_url}'>{config.instagram_url}</a>\n\n"
        f"📊 <i>Показано {index + 1} из {total} товаров в категории</i>"
    )
    return "\n".join(lines)


async def send_furniture_item(
    message: types.Message,
    category_id: int,
    filter_type: str,
    filter_val: str,
    index: int,
) -> None:
    crud_cat = CrudCategory()
    category = await crud_cat.get_category_by_id(category_id)
    if not category:
        await message.answer("⚠️ Категория не найдена.", reply_markup=back_to_main_inline_kb())
        return

    country_origin = COUNTRY_CODE_MAP.get(filter_val) if filter_type == "country" else None
    kitchen_type = KITCHEN_CODE_MAP.get(filter_val) if filter_type == "kitchen" else None

    crud_furn = CrudFurniture()
    items = await crud_furn.get_furniture_filtered(
        category_name=category.name,
        country_origin=country_origin,
        kitchen_type=kitchen_type,
    )

    if filter_type in ("country", "kitchen"):
        back_callback = f"cat:{category.id}"
    else:
        back_callback = "back_to_main"

    if not items:
        await message.answer(
            f"😔 В категории <b>«{category.name}»</b> по выбранным параметрам пока нет товаров.",
            reply_markup=product_navigation_inline_kb(
                category_id=category.id,
                filter_type=filter_type,
                filter_val=filter_val,
                current_index=0,
                total_count=0,
                back_callback=back_callback,
            ),
        )
        return

    safe_index = max(0, min(index, len(items) - 1))
    item = items[safe_index]
    caption = format_furniture_card(item, safe_index, len(items))
    nav_kb = product_navigation_inline_kb(
        category_id=category.id,
        filter_type=filter_type,
        filter_val=filter_val,
        current_index=safe_index,
        total_count=len(items),
        back_callback=back_callback,
    )

    photos = item.photos or []
    if len(photos) == 1:
        await message.answer_photo(
            photo=photos[0].file_path,
            caption=caption,
            reply_markup=nav_kb,
        )
    elif len(photos) > 1:
        media_group = [
            InputMediaPhoto(media=photo.file_path)
            for photo in photos[:10]
        ]
        await message.answer_media_group(media=media_group)
        await message.answer(
            text=caption,
            reply_markup=nav_kb,
            disable_web_page_preview=True,
        )
    else:
        await message.answer(
            text=caption,
            reply_markup=nav_kb,
            disable_web_page_preview=True,
        )


@router.callback_query(F.data.startswith("cat:"))
async def select_category_callback(callback: types.CallbackQuery) -> None:
    await callback.answer()
    category_id = int(callback.data.split(":")[1])

    crud_cat = CrudCategory()
    category = await crud_cat.get_category_by_id(category_id)
    if not category:
        await callback.message.answer("⚠️ Категория не найдена.", reply_markup=back_to_main_inline_kb())
        return

    if category.subcategory_type == "country":
        await callback.message.answer(
            f"📁 Выбрана категория: <b>{category.name}</b>\n\n"
            "🌍 Отлично! Теперь выберите <b>страну производства</b>:",
            reply_markup=country_filter_inline_kb(category.id),
        )
    elif category.subcategory_type == "kitchen":
        await callback.message.answer(
            f"📁 Выбрана категория: <b>{category.name}</b>\n\n"
            "🍳 Отлично! Теперь выберите <b>тип кухни</b>:",
            reply_markup=kitchen_filter_inline_kb(category.id),
        )
    else:
        await send_furniture_item(
            message=callback.message,
            category_id=category.id,
            filter_type="all",
            filter_val="all",
            index=0,
        )


@router.callback_query(F.data.startswith("sub:"))
async def select_subcategory_callback(callback: types.CallbackQuery) -> None:
    await callback.answer()
    _, cat_id_str, filter_type, filter_val = callback.data.split(":")
    await send_furniture_item(
        message=callback.message,
        category_id=int(cat_id_str),
        filter_type=filter_type,
        filter_val=filter_val,
        index=0,
    )


@router.callback_query(F.data.startswith("item:"))
async def paginate_furniture_callback(callback: types.CallbackQuery) -> None:
    await callback.answer()
    _, cat_id_str, filter_type, filter_val, idx_str = callback.data.split(":")
    await send_furniture_item(
        message=callback.message,
        category_id=int(cat_id_str),
        filter_type=filter_type,
        filter_val=filter_val,
        index=int(idx_str),
    )


@router.callback_query(F.data == "noop")
async def noop_callback(callback: types.CallbackQuery) -> None:
    await callback.answer()