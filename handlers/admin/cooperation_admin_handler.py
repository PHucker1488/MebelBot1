from aiogram import Router, F, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from database.crud import CrudCooperation
from keyboards.admin_kb import admin_main_inline_kb

router = Router()


@router.callback_query(F.data == "admin_cooperation_list")
async def show_cooperation_requests(callback: types.CallbackQuery) -> None:
    await callback.answer()
    crud = CrudCooperation()
    requests = await crud.get_all_requests()

    if not requests:
        await callback.message.answer(
            "📭 Новых заявок на сотрудничество пока нет.",
            reply_markup=admin_main_inline_kb(),
        )
        return

    for req in requests[:10]:
        username_str = f"@{req.username}" if req.username else f"ID: {req.telegram_id}"
        date_str = req.created_at.strftime("%d.%m.%Y %H:%M") if req.created_at else "-"
        text = (
            f"🤝 <b>Заявка #{req.id}</b> от {date_str}\n"
            f"👤 Имя: <b>{req.full_name}</b> ({username_str})\n"
            f"📞 Телефон: <code>{req.phone}</code>\n"
            f"💬 Сообщение:\n{req.message}"
        )
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="✅ Обработано (Удалить)",
                        callback_data=f"del_coop:{req.id}",
                    )
                ]
            ]
        )
        await callback.message.answer(text, reply_markup=kb)

    await callback.message.answer("Управление:", reply_markup=admin_main_inline_kb())


@router.callback_query(F.data.startswith("del_coop:"))
async def delete_cooperation_request(callback: types.CallbackQuery) -> None:
    req_id = int(callback.data.split(":")[1])
    crud = CrudCooperation()
    await crud.delete_request(req_id)
    await callback.answer("Заявка закрыта")
    await callback.message.delete()