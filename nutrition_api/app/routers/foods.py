from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import FoodItem
from app.schemas import FoodItemOut

router = APIRouter(prefix="/api/foods", tags=["foods"])


@router.get("", response_model=list[FoodItemOut])
def search_foods(
    q: str | None = Query(None, description="Substring match on description"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(FoodItem)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(FoodItem.description.ilike(like))
    return query.order_by(FoodItem.description).limit(limit).all()
