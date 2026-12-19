from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from database.crud import CrudCooperation
from keyboards.admin_kb import cancel_reply_kb
from keyboards.user_kb import back_to_main_inline_kb
from state.fsm_states import CooperationStates

router = Router()


@router.message(CooperationStates.full_name, F.text == "❌ Отмена")
@router.message(CooperationStates.phone, F.text == "❌ Отмена")
@router.message(CooperationStates.message, F.text == "❌ Отмена")
async def cancel_cooperation(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "❌ Оформление заявки отменено.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Вернуться в каталог:", reply_markup=back_to_main_inline_kb())


@router.callback_query(F.data == "cooperation_start")
async def start_cooperation(callback: types.CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await state.set_state(CooperationStates.full_name)
    await callback.message.answer(
        "🤝 <b>Заявка на сотрудничество</b>\n\n"
        "Мы открыты к партнёрству с дизайнерами, дилерами и производителями.\n\n"
        "<b>Шаг 1 из 3:</b> Введите ваше имя или название компании:",
        reply_markup=cancel_reply_kb(),
    )


@router.message(CooperationStates.full_name)
async def process_coop_name(message: types.Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip():
        await message.answer("⚠️ Введите ваше имя текстом:")
        return

    await state.update_data(full_name=message.text.strip())
    await state.set_state(CooperationStates.phone)
    await message.answer(
        "<b>Шаг 2 из 3:</b> Введите ваш контактный номер телефона:",
        reply_markup=cancel_reply_kb(),
    )


@router.message(CooperationStates.phone)
async def process_coop_phone(message: types.Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip():
        await message.answer("⚠️ Введите корректный номер телефона:")
        return

    await state.update_data(phone=message.text.strip())
    await state.set_state(CooperationStates.message)
    await message.answer(
        "<b>Шаг 3 из 3:</b> Опишите ваше предложение о сотрудничестве:",
        reply_markup=cancel_reply_kb(),
    )


@router.message(CooperationStates.message)
async def process_coop_message(message: types.Message, state: FSMContext) -> None:
    if not message.text or not message.text.strip():
        await message.answer("⚠️ Введите текст вашего предложения:")
        return

    data = await state.get_data()
    crud = CrudCooperation()
    await crud.create_request(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        full_name=data["full_name"],
        phone=data["phone"],
        message=message.text.strip(),
    )

    await state.clear()
    await message.answer(
        "✅ <b>Спасибо! Ваша заявка на сотрудничество успешно отправлена.</b>\n"
        "Наши менеджеры свяжутся с вами в ближайшее время.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Вернуться в каталог:", reply_markup=back_to_main_inline_kb())