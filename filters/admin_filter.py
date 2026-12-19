from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery
from config import config
from database.crud import CrudUser


class IsAdminFilter(BaseFilter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user = event.from_user
        if not user:
            return False
        if user.id in config.admin_ids:
            return True
        crud = CrudUser()
        return await crud.is_user_admin(user.id)