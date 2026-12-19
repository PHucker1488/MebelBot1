import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    BigInteger,
    Boolean,
    DateTime,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    telegram_id = Column(BigInteger, unique=True, nullable=False, index=True)
    username = Column(String, nullable=True)
    firstname = Column(String, nullable=True)
    lastname = Column(String, nullable=True)
    registration_date = Column(DateTime, default=datetime.now)
    is_admin = Column(Boolean, default=False, nullable=False)


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(120), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    subcategory_type = Column(String(32), nullable=False, default="none")
    created_at = Column(DateTime, default=datetime.now)


class Furniture(Base):
    __tablename__ = "furniture"

    id = Column(Integer, primary_key=True, autoincrement=True)
    description = Column(Text, nullable=False)
    category_name = Column(String(120), nullable=False, index=True)
    country_origin = Column(String(64), nullable=False, default="🇷🇺 Россия")
    kitchen_type = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.now)

    photos = relationship(
        "FurniturePhoto",
        back_populates="furniture",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class FurniturePhoto(Base):
    __tablename__ = "furniture_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    furniture_id = Column(
        Integer,
        ForeignKey("furniture.id", ondelete="CASCADE"),
        nullable=False,
    )
    file_path = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.now)

    furniture = relationship("Furniture", back_populates="photos")


class Cooperation(Base):
    __tablename__ = "cooperations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, nullable=False)
    username = Column(String, nullable=True)
    full_name = Column(String(150), nullable=False)
    phone = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)