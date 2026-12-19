from aiogram import Router
from handlers.admin import admin_router
from handlers.admin.user import user_router

main_router = Router(name="main_router")
main_router.include_routers(admin_router, user_router)

__all__ = ["main_router"]