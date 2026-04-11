# Nutrition & Meal Log API

XJCO3011 coursework backend: **USDA FoodData Central (Foundation Foods)** in SQLite + `**MealLog` CRUD** + daily macro summary.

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

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  
- Health: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

## Main endpoints


| Method | Path                                       | Purpose                                       |
| ------ | ------------------------------------------ | --------------------------------------------- |
| GET    | `/api/foods?q=milk&limit=20`               | Search imported foods (pick `fdc_id`)         |
| POST   | `/api/meal-logs`                           | Create meal log                               |
| GET    | `/api/meal-logs`                           | List (optional `?eaten_date=YYYY-MM-DD`)      |
| GET    | `/api/meal-logs/{id}`                      | Get one                                       |
| PATCH  | `/api/meal-logs/{id}`                      | Update                                        |
| DELETE | `/api/meal-logs/{id}`                      | Delete                                        |
| GET    | `/api/stats/daily-summary?date=YYYY-MM-DD` | Sum kcal / protein / fat / carbs for that day |


Nutrients use USDA `food_nutrient.amount` per **100 g**; totals scale by `portion_grams / 100`.

## Re-import CSV

Re-running `python scripts\import_fdc.py` **drops** all tables (including meal logs) and reloads reference data.

## Data citation

Reference data: **USDA FoodData Central**, Foundation Foods CSV bundle — see your technical report for full citation and download date.

## API documentation (PDF)

Assessment requires a **PDF** of the API documentation and a link from this README.

- **File in this repo:** `[docs/API_Reference.pdf](docs/API_Reference.pdf)`  
- **View on GitHub (after push):** open the `docs` folder in the repository and click `API_Reference.pdf`, or use:  
`https://github.com/Ranran-1022/Nutrition-Meal-Log-API/blob/main/docs/API_Reference.pdf`

The PDF was exported from the interactive OpenAPI UI (`/docs`) when the server is running. Live docs: `http://127.0.0.1:8000/docs` · OpenAPI JSON: `/openapi.json`.

**Authentication:** none (local coursework demo). **Typical errors:** `404` (unknown `fdc_id` or `meal_id`), `422` (validation, e.g. non-positive `portion_grams`).