

import asyncio
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, get_db, Base
import models
import schemas
import auth

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.goals import router as goals_router
from app.routers.advisor_notes import router as advisor_notes_router
from app.routers.plans import router as plans_router
from app.routers.sleep import router as sleep_router
from app.routers.water import router as water_router
from app.routers.workouts import router as workouts_router
from app.routers.nutrition import router as nutrition_router
from app.routers.progress import router as progress_router
from app.routers.summary import router as summary_router
from app.routers.notifications import router as notifications_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("  Database tables created / verified.")
    await asyncio.sleep(0)
    yield
    print("  Fitness Tracker API shutting down.")


app = FastAPI(
    title=" Fitness Tracker API",
    description=(
        "Industry-standard FastAPI REST API.\n\n"
        "**Roles:** Admin · Fitness Advisor · User\n\n"
        "**Features:** Workouts · Nutrition · Progress · Goals · "
        "Advisor Notes · Workout Plans · Sleep · Water Intake"
    ),
    version="4.0.0",
    lifespan=lifespan,
    swagger_ui_parameters={
    },
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(goals_router)
app.include_router(advisor_notes_router)
app.include_router(plans_router)
app.include_router(sleep_router)
app.include_router(water_router)
app.include_router(workouts_router)
app.include_router(nutrition_router)
app.include_router(progress_router)
app.include_router(notifications_router)
app.include_router(summary_router)


# ══════════════════════════════════════════
# ROOT
# ══════════════════════════════════════════

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Welcome to the Fitness Tracker API 🏋️",
        "version": "4.0.0",
        "docs":    "/docs",
        "sdg":     "SDG 3 – Good Health and Well-Being",
        "roles":   ["admin", "fitness_advisor", "user"],
        "features": [
            "Workouts", "Nutrition", "Progress",
            "Goals", "Advisor Notes", "Workout Plans",
            "Sleep Tracking", "Water Intake"
        ],
    }




