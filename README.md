# Nutrition & Meal Log API

XJCO3011 coursework backend: **USDA FoodData Central (Foundation Foods)** in SQLite + **`MealLog` CRUD** + daily macro summary.

**Not medical or dietary advice.**

## Prerequisites

- Python 3.11+
- Your downloaded CSV folder (same level as `nutrition_api`):  
  `../FoodData_Central_foundation_food_csv_*/FoodData_Central_foundation_food_csv_*/`

Or set `FDC_CSV_DIR` to that inner folder path.

## Setup

```powershell
cd nutrition_api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\import_fdc.py
```

## Run API

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Swagger UI: http://127.0.0.1:8000/docs  
- Health: http://127.0.0.1:8000/health  

## Main endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/foods?q=milk&limit=20` | Search imported foods (pick `fdc_id`) |
| POST | `/api/meal-logs` | Create meal log |
| GET | `/api/meal-logs` | List (optional `?eaten_date=YYYY-MM-DD`) |
| GET | `/api/meal-logs/{id}` | Get one |
| PATCH | `/api/meal-logs/{id}` | Update |
| DELETE | `/api/meal-logs/{id}` | Delete |
| GET | `/api/stats/daily-summary?date=YYYY-MM-DD` | Sum kcal / protein / fat / carbs for that day |

Nutrients use USDA `food_nutrient.amount` per **100 g**; totals scale by `portion_grams / 100`.

## Re-import CSV

Re-running `python scripts\import_fdc.py` **drops** all tables (including meal logs) and reloads reference data.
