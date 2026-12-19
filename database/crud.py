import logging
from typing import Optional, List
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from database.engine import AsyncSessionLocal
from database.models import User, Cooperation, Category, Furniture, FurniturePhoto

logger = logging.getLogger(__name__)

DEFAULT_CATEGORIES = [
    ("🛏 Спальная мебель", "Комплекты и элементы для спальни", "country"),
    ("🍳 Кухонная мебель", "Прямые и угловые кухонные гарнитуры", "kitchen"),
    ("🛋 Мягкая мебель", "Диваны, кресла и пуфы", "country"),
    ("🪑 Столы и стулья", "Обеденные группы, столы и стулья", "country"),
    ("🗄 Тумбы и комоды", "Тумбы под ТВ, прикроватные тумбы и комоды", "none"),
    ("🛌 Матрасы", "Ортопедические и анатомические матрасы", "none"),
    ("🛏 Кровати", "Односпальные и двуспальные кровати", "none"),
    ("🚪 Шкафы", "Шкафы-купе и распашные шкафы", "none"),
]


class CrudUser:
    async def get_or_create_user(
        self,
        telegram_id: int,
        username: Optional[str],
        firstname: Optional[str],
        lastname: Optional[str],
        is_admin: bool = False,
    ) -> User:
        async with AsyncSessionLocal() as session:
            stmt = select(User).where(User.telegram_id == telegram_id)
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()

            if user:
                updated = False
                if user.username != username:
                    user.username = username
                    updated = True
                if user.firstname != firstname:
                    user.firstname = firstname
                    updated = True
                if user.lastname != lastname:
                    user.lastname = lastname
                    updated = True
                if is_admin and not user.is_admin:
                    user.is_admin = True
                    updated = True
                if updated:
                    await session.commit()
                    await session.refresh(user)
                return user

            new_user = User(
                telegram_id=telegram_id,
                username=username,
                firstname=firstname,
                lastname=lastname,
                is_admin=is_admin,
            )
            session.add(new_user)
            await session.commit()
            await session.refresh(new_user)
            return new_user

    async def is_user_admin(self, telegram_id: int) -> bool:
        async with AsyncSessionLocal() as session:
            stmt = select(User.is_admin).where(User.telegram_id == telegram_id)
            result = await session.execute(stmt)
            val = result.scalar_one_or_none()
            return bool(val)


class CrudCategory:
    async def seed_default_categories(self) -> None:
        async with AsyncSessionLocal() as session:
            stmt = select(Category.id).limit(1)
            result = await session.execute(stmt)
            if result.scalar_one_or_none() is not None:
                return

            for name, desc, sub_type in DEFAULT_CATEGORIES:
                session.add(
                    Category(
                        name=name,
                        description=desc,
                        subcategory_type=sub_type,
                    )
                )
            await session.commit()

    async def get_all_categories(self) -> List[Category]:
        async with AsyncSessionLocal() as session:
            stmt = select(Category).order_by(Category.id.asc())
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_category_by_id(self, category_id: int) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            stmt = select(Category).where(Category.id == category_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def get_category_by_name(self, name: str) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            stmt = select(Category).where(Category.name == name)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def create_category(
        self,
        name: str,
        subcategory_type: str = "none",
        description: Optional[str] = None,
    ) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            try:
                existing = await session.execute(
                    select(Category).where(Category.name.ilike(name.strip()))
                )
                if existing.scalar_one_or_none() is not None:
                    return None

                category = Category(
                    name=name.strip(),
                    description=description.strip() if description else None,
                    subcategory_type=subcategory_type,
                )
                session.add(category)
                await session.commit()
                await session.refresh(category)
                return category
            except IntegrityError:
                await session.rollback()
                return None
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error creating category: %s", e)
                return None

    async def delete_category(self, category_id: int) -> bool:
        async with AsyncSessionLocal() as session:
            try:
                cat = await self.get_category_by_id(category_id)
                if not cat:
                    return False
                await session.execute(delete(Furniture).where(Furniture.category_name == cat.name))
                await session.execute(delete(Category).where(Category.id == category_id))
                await session.commit()
                return True
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error deleting category: %s", e)
                return False


class CrudFurniture:
    async def add_furniture(
        self,
        category_name: str,
        description: str,
        country_origin: str,
        photo_file_ids: List[str],
        kitchen_type: Optional[str] = None,
    ) -> Optional[Furniture]:
        async with AsyncSessionLocal() as session:
            try:
                item = Furniture(
                    category_name=category_name,
                    description=description,
                    country_origin=country_origin,
                    kitchen_type=kitchen_type,
                )
                session.add(item)
                await session.flush()

                for file_id in photo_file_ids:
                    session.add(
                        FurniturePhoto(
                            furniture_id=item.id,
                            file_path=file_id,
                        )
                    )

                await session.commit()
                await session.refresh(item)
                return item
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error adding furniture: %s", e)
                return None

    async def get_furniture_filtered(
        self,
        category_name: str,
        country_origin: Optional[str] = None,
        kitchen_type: Optional[str] = None,
    ) -> List[Furniture]:
        async with AsyncSessionLocal() as session:
            stmt = select(Furniture).where(Furniture.category_name == category_name)
            if country_origin:
                stmt = stmt.where(Furniture.country_origin == country_origin)
            if kitchen_type:
                stmt = stmt.where(Furniture.kitchen_type == kitchen_type)
            stmt = stmt.order_by(Furniture.id.desc())
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_all_furniture(self) -> List[Furniture]:
        async with AsyncSessionLocal() as session:
            stmt = select(Furniture).order_by(Furniture.id.desc())
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def get_furniture_by_id(self, furniture_id: int) -> Optional[Furniture]:
        async with AsyncSessionLocal() as session:
            stmt = select(Furniture).where(Furniture.id == furniture_id)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def delete_furniture(self, furniture_id: int) -> bool:
        async with AsyncSessionLocal() as session:
            try:
                item = await session.get(Furniture, furniture_id)
                if not item:
                    return False
                await session.delete(item)
                await session.commit()
                return True
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error deleting furniture: %s", e)
                return False


class CrudCooperation:
    async def create_request(
        self,
        telegram_id: int,
        username: Optional[str],
        full_name: str,
        phone: str,
        message: str,
    ) -> Optional[Cooperation]:
        async with AsyncSessionLocal() as session:
            try:
                req = Cooperation(
                    telegram_id=telegram_id,
                    username=username,
                    full_name=full_name,
                    phone=phone,
                    message=message,
                )
                session.add(req)
                await session.commit()
                await session.refresh(req)
                return req
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error creating cooperation request: %s", e)
                return None

    async def get_all_requests(self) -> List[Cooperation]:
        async with AsyncSessionLocal() as session:
            stmt = select(Cooperation).order_by(Cooperation.id.desc())
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def delete_request(self, request_id: int) -> bool:
        async with AsyncSessionLocal() as session:
            try:
                await session.execute(delete(Cooperation).where(Cooperation.id == request_id))
                await session.commit()
                return True
            except SQLAlchemyError as e:
                await session.rollback()
                logger.error("Error deleting cooperation request: %s", e)
                return False