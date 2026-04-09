import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FoodItem, MealLog
from app.schemas import MealLogCreate, MealLogOut, MealLogUpdate

router = APIRouter(prefix="/api/meal-logs", tags=["meal-logs"])


def _get_food_or_404(db: Session, fdc_id: int) -> None:
    if db.get(FoodItem, fdc_id) is None:
        raise HTTPException(status_code=404, detail="fdc_id not found in imported foods")


@router.post("", response_model=MealLogOut, status_code=201)
def create_meal_log(payload: MealLogCreate, db: Session = Depends(get_db)):
    _get_food_or_404(db, payload.fdc_id)
    row = MealLog(
        eaten_date=payload.eaten_date,
        fdc_id=payload.fdc_id,
        portion_grams=payload.portion_grams,
        notes=payload.notes,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("", response_model=list[MealLogOut])
def list_meal_logs(
    eaten_date: datetime.date | None = Query(None, description="Filter by calendar date"),
    db: Session = Depends(get_db),
):
    q = db.query(MealLog)
    if eaten_date is not None:
        q = q.filter(MealLog.eaten_date == eaten_date)
    return q.order_by(MealLog.id.desc()).all()


@router.get("/{meal_id}", response_model=MealLogOut)
def get_meal_log(meal_id: int, db: Session = Depends(get_db)):
    row = db.get(MealLog, meal_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Meal log not found")
    return row


@router.patch("/{meal_id}", response_model=MealLogOut)
def update_meal_log(meal_id: int, payload: MealLogUpdate, db: Session = Depends(get_db)):
    row = db.get(MealLog, meal_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Meal log not found")
    data = payload.model_dump(exclude_unset=True)
    if "fdc_id" in data and data["fdc_id"] is not None:
        _get_food_or_404(db, data["fdc_id"])
    for k, v in data.items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{meal_id}", status_code=204)
def delete_meal_log(meal_id: int, db: Session = Depends(get_db)):
    row = db.get(MealLog, meal_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Meal log not found")
    db.delete(row)
    db.commit()
    return None
