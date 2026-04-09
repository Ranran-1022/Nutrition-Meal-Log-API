from fastapi import FastAPI

from app.database import Base, engine
from app.routers import foods, meal_logs, stats

app = FastAPI(
    title="Nutrition & Meal Log API",
    description="Coursework API: USDA FoodData Central (Foundation Foods) + MealLog CRUD. Not medical advice.",
    version="0.1.0",
)

app.include_router(meal_logs.router)
app.include_router(stats.router)
app.include_router(foods.router)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health():
    return {"status": "ok"}
