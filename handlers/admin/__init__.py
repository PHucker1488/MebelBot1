from aiogram import Router
from filters.admin_filter import IsAdminFilter
from handlers.admin.admin_panel_handler import router as admin_panel_router
from handlers.admin.list_categories_furniture_handler import router as list_categories_router
from handlers.admin.new_category_handler import router as new_category_router
from handlers.admin.new_furniture_handler import router as new_furniture_router
from handlers.admin.delete_category_handler import router as delete_category_router
from handlers.admin.delete_furniture import router as delete_furniture_router
from handlers.admin.cooperation_admin_handler import router as cooperation_admin_router

admin_router = Router(name="admin_router")
admin_router.message.filter(IsAdminFilter())
admin_router.callback_query.filter(IsAdminFilter())

admin_router.include_routers(
    admin_panel_router,
    list_categories_router,
    new_category_router,
    new_furniture_router,
    delete_category_router,
    delete_furniture_router,
    cooperation_admin_router,
)

__all__ = ["admin_router"]