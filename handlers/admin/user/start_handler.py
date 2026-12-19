from aiogram import Router, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from config import config
from database.crud import CrudUser, CrudCategory
from keyboards.user_kb import main_menu_inline_kb

router = Router()

WELCOME_TEXT = (
    "✨ <b>Добро пожаловать в мебельный бот Onda Mebel!</b> ✨\n\n"
    "🏠 Здесь вы найдёте стильную и качественную мебель для любого интерьера.\n\n"
    "🛋 <b>Наш каталог включает:</b>\n"
    "• Спальни и матрасы\n"
    "• Кухонные гарнитуры\n"
    "• Мягкую мебель\n"
    "• Столы и стулья\n"
    "• Тумбы и комоды\n"
    "• Шкафы-купе и гардеробные\n\n"
    "📋 <b>Как сделать заказ:</b>\n"
    "1. Выберите категорию мебели\n"
    "2. Просмотрите модели и характеристики\n"
    "3. Свяжитесь с нами для оформления заказа\n\n"
    "👇 <b>Выберите категорию из меню ниже:</b>"
)


@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    user = message.from_user
    is_admin_env = user.id in config.admin_ids

    crud_user = CrudUser()
    db_user = await crud_user.get_or_create_user(
        telegram_id=user.id,
        username=user.username,
        firstname=user.first_name,
        lastname=user.last_name,
        is_admin=is_admin_env,
    )

    crud_cat = CrudCategory()
    categories = await crud_cat.get_all_categories()

    await message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_inline_kb(
            categories=categories,
            is_admin=db_user.is_admin or is_admin_env,
        ),
    )


@router.callback_query(F.data == "back_to_main")
async def cb_back_to_main(callback: types.CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.answer()
    user = callback.from_user
    is_admin_env = user.id in config.admin_ids

    crud_user = CrudUser()
    is_admin_db = await crud_user.is_user_admin(user.id)

    crud_cat = CrudCategory()
    categories = await crud_cat.get_all_categories()

    await callback.message.answer(
        WELCOME_TEXT,
        reply_markup=main_menu_inline_kb(
            categories=categories,
            is_admin=is_admin_db or is_admin_env,
        ),
    )