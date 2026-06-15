"""
routers/summary.py - Fitness Summary Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles the user dashboard summary endpoint.
"""

import asyncio
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, cast, Date
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/summary",
    tags=["Summary"],
)


@router.get(
    "/",
    response_model=schemas.FitnessSummary,
    summary="GET — My fitness dashboard",
)
async def get_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    await asyncio.sleep(0)
    uid = current_user.id
    today = datetime.now(timezone.utc).date()

    workout_stats = db.query(
        func.count(models.Workout.id).label("total"),
        func.coalesce(func.sum(models.Workout.duration_minutes), 0).label("minutes"),
        func.coalesce(func.sum(models.Workout.calories_burned), 0.0).label("burned"),
    ).filter(models.Workout.user_id == uid).one()

    nutrition_stats = db.query(
        func.count(models.NutritionLog.id).label("total"),
        func.coalesce(func.sum(models.NutritionLog.calories), 0.0).label("calories"),
    ).filter(models.NutritionLog.user_id == uid).one()

    water_today = db.query(
        func.coalesce(func.sum(models.WaterLog.amount_ml), 0.0)
    ).filter(
        models.WaterLog.user_id == uid,
        cast(models.WaterLog.log_date, Date) == today,
    ).scalar()

    avg_sleep = db.query(
        func.coalesce(func.avg(models.SleepLog.hours_slept), 0.0)
    ).filter(models.SleepLog.user_id == uid).scalar()

    latest = (
        db.query(models.Progress)
        .filter(models.Progress.user_id == uid)
        .order_by(models.Progress.record_date.desc())
        .first()
    )

    active_goals = db.query(func.count(models.FitnessGoal.id)).filter(
        models.FitnessGoal.user_id == uid,
        models.FitnessGoal.status == models.GoalStatus.active,
    ).scalar()

    return schemas.FitnessSummary(
        total_workouts=workout_stats.total,
        total_workout_minutes=workout_stats.minutes,
        total_calories_burned=float(workout_stats.burned),
        total_nutrition_logs=nutrition_stats.total,
        total_calories_consumed=float(nutrition_stats.calories),
        total_water_ml_today=float(water_today or 0),
        avg_sleep_hours=round(float(avg_sleep or 0), 1),
        latest_weight_kg=latest.weight_kg if latest else None,
        latest_bmi=latest.bmi if latest else None,
        active_goals=active_goals or 0,
    )
