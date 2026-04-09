import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.constants import NID_CARB_G, NID_ENERGY_KCAL, NID_FAT_G, NID_PROTEIN_G
from app.database import get_db
from app.models import FoodNutrient, MealLog
from app.schemas import DailySummaryOut

router = APIRouter(prefix="/api/stats", tags=["stats"])


def _scaled_amount(db: Session, fdc_id: int, nutrient_id: int, portion_grams: float) -> float:
    row = (
        db.query(FoodNutrient)
        .filter(
            FoodNutrient.fdc_id == fdc_id,
            FoodNutrient.nutrient_id == nutrient_id,
        )
        .first()
    )
    if row is None:
        return 0.0
    return float(row.amount) * (portion_grams / 100.0)


@router.get("/daily-summary", response_model=DailySummaryOut)
def daily_summary(
    summary_date: datetime.date = Query(..., alias="date", description="Calendar date YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    logs = db.query(MealLog).filter(MealLog.eaten_date == summary_date).all()
    total_kcal = total_p = total_f = total_c = 0.0
    for m in logs:
        total_kcal += _scaled_amount(db, m.fdc_id, NID_ENERGY_KCAL, m.portion_grams)
        total_p += _scaled_amount(db, m.fdc_id, NID_PROTEIN_G, m.portion_grams)
        total_f += _scaled_amount(db, m.fdc_id, NID_FAT_G, m.portion_grams)
        total_c += _scaled_amount(db, m.fdc_id, NID_CARB_G, m.portion_grams)
    return DailySummaryOut(
        date=summary_date,
        total_energy_kcal=round(total_kcal, 2),
        total_protein_g=round(total_p, 2),
        total_fat_g=round(total_f, 2),
        total_carbohydrate_g=round(total_c, 2),
        meal_count=len(logs),
    )
