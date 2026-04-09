import datetime
from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class MealLogCreate(BaseModel):
    eaten_date: datetime.date
    fdc_id: Annotated[int, Field(gt=0)]
    portion_grams: Annotated[float, Field(gt=0)]
    notes: str | None = None


class MealLogUpdate(BaseModel):
    eaten_date: datetime.date | None = None
    fdc_id: Annotated[int, Field(gt=0)] | None = None
    portion_grams: Annotated[float, Field(gt=0)] | None = None
    notes: str | None = None


class MealLogOut(BaseModel):
    id: int
    eaten_date: datetime.date
    fdc_id: int
    portion_grams: float
    notes: str | None

    model_config = {"from_attributes": True}


class DailySummaryOut(BaseModel):
    date: datetime.date
    total_energy_kcal: float
    total_protein_g: float
    total_fat_g: float
    total_carbohydrate_g: float
    meal_count: int


class FoodItemOut(BaseModel):
    fdc_id: int
    description: str
    food_category_id: int | None

    model_config = {"from_attributes": True}
