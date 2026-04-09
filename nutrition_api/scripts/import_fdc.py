"""
Import USDA FoodData Central Foundation Foods CSV bundle into SQLite.
Run from repo root or set FDC_CSV_DIR to the folder containing food.csv, nutrient.csv, food_nutrient.csv.

  cd nutrition_api
  python -m scripts.import_fdc

Or:
  set FDC_CSV_DIR=path\\to\\FoodData_Central_foundation_food_csv_2025-12-18\\FoodData_Central_foundation_food_csv_2025-12-18
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

# Allow running as `python scripts/import_fdc.py`
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Base, FoodItem, FoodNutrient, Nutrient


def _default_csv_dir() -> Path:
    env = os.environ.get("FDC_CSV_DIR")
    if env:
        return Path(env)
    return (
        _ROOT.parent
        / "FoodData_Central_foundation_food_csv_2025-12-18"
        / "FoodData_Central_foundation_food_csv_2025-12-18"
    )


def load_foundation_foods(csv_dir: Path) -> list[dict]:
    path = csv_dir / "food.csv"
    rows: list[dict] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("data_type") == "foundation_food":
                rows.append(row)
    return rows


def import_nutrients(session: Session, csv_dir: Path) -> None:
    path = csv_dir / "nutrient.csv"
    batch: list[Nutrient] = []
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append(
                Nutrient(
                    id=int(row["id"]),
                    name=row["name"] or "",
                    unit_name=row["unit_name"] or "",
                )
            )
    session.add_all(batch)
    session.flush()
    print(f"nutrients: {len(batch)}")


def import_food_items(session: Session, foundation_rows: list[dict]) -> set[int]:
    batch: list[FoodItem] = []
    ids: set[int] = set()
    for row in foundation_rows:
        fid = int(row["fdc_id"])
        ids.add(fid)
        cat_raw = row.get("food_category_id") or ""
        cat: int | None = int(cat_raw) if str(cat_raw).strip() != "" else None
        batch.append(
            FoodItem(
                fdc_id=fid,
                description=row["description"] or "",
                food_category_id=cat,
            )
        )
    session.add_all(batch)
    session.flush()
    print(f"food_items (foundation_food): {len(batch)}")
    return ids


def import_food_nutrients(session: Session, csv_dir: Path, fdc_ids: set[int]) -> None:
    path = csv_dir / "food_nutrient.csv"
    batch: list[FoodNutrient] = []
    n = 0
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fdc_id = int(row["fdc_id"])
            if fdc_id not in fdc_ids:
                continue
            amount = row.get("amount") or "0"
            try:
                amt = float(amount)
            except ValueError:
                continue
            batch.append(
                FoodNutrient(
                    id=int(row["id"]),
                    fdc_id=fdc_id,
                    nutrient_id=int(row["nutrient_id"]),
                    amount=amt,
                )
            )
            n += 1
            if len(batch) >= 8000:
                session.add_all(batch)
                session.flush()
                batch.clear()
    if batch:
        session.add_all(batch)
    print(f"food_nutrients (filtered): {n}")


def main() -> None:
    csv_dir = _default_csv_dir()
    if not (csv_dir / "food.csv").exists():
        print(f"Missing food.csv under: {csv_dir}")
        print("Set FDC_CSV_DIR to the directory that contains food.csv, nutrient.csv, food_nutrient.csv")
        sys.exit(1)

    print(f"CSV dir: {csv_dir}")
    foundation_rows = load_foundation_foods(csv_dir)
    if not foundation_rows:
        print("No foundation_food rows found in food.csv")
        sys.exit(1)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        import_nutrients(session, csv_dir)
        fdc_ids = import_food_items(session, foundation_rows)
        import_food_nutrients(session, csv_dir, fdc_ids)
        session.commit()
        print("Import OK.")
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()


if __name__ == "__main__":
    main()
