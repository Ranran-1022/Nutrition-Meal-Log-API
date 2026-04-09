import datetime

from sqlalchemy import Date, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Nutrient(Base):
    __tablename__ = "nutrients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(512))
    unit_name: Mapped[str] = mapped_column(String(32))


class FoodItem(Base):
    __tablename__ = "food_items"

    fdc_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    description: Mapped[str] = mapped_column(String(512))
    food_category_id: Mapped[int | None] = mapped_column(Integer, nullable=True)

    nutrient_rows: Mapped[list["FoodNutrient"]] = relationship(back_populates="food")


class FoodNutrient(Base):
    __tablename__ = "food_nutrients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fdc_id: Mapped[int] = mapped_column(ForeignKey("food_items.fdc_id"), index=True)
    nutrient_id: Mapped[int] = mapped_column(ForeignKey("nutrients.id"), index=True)
    amount: Mapped[float] = mapped_column(Float)

    food: Mapped["FoodItem"] = relationship(back_populates="nutrient_rows")


class MealLog(Base):
    __tablename__ = "meal_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    eaten_date: Mapped[datetime.date] = mapped_column(Date)
    fdc_id: Mapped[int] = mapped_column(ForeignKey("food_items.fdc_id"), index=True)
    portion_grams: Mapped[float] = mapped_column(Float)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
