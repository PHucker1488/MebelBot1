from aiogram import Router, F, types
from config import config
from keyboards.user_kb import back_to_main_inline_kb

router = Router()


@router.callback_query(F.data == "about_company")
async def cb_about_company(callback: types.CallbackQuery) -> None:
    await callback.answer()
    text = (
        "🏢 <b>О компании Onda Mebel</b>\n\n"
        "Мы предлагаем качественную корпусную и мягкую мебель от ведущих фабрик "
        "<b>России и Турции</b>.\n\n"
        "✨ <b>Наши преимущества:</b>\n"
        "• Прямые поставки с фабрик без лишних наценок\n"
        "• Гарантия качества на все изделия\n"
        "• Доставка и профессиональная сборка\n"
        "• Индивидуальный подбор под ваш интерьер\n\n"
        "📞 <b>Связаться с нами:</b>\n"
        f"• WhatsApp: <a href='{config.whatsapp_url}'>Написать в WhatsApp</a>\n"
        f"• Telegram: <a href='{config.telegram_manager_url}'>Менеджер в Telegram</a>\n"
        f"• Instagram: <a href='{config.instagram_url}'>Наш профиль Instagram</a>"
    )
    await callback.message.answer(
        text,
        reply_markup=back_to_main_inline_kb(),
        disable_web_page_preview=True,
    )