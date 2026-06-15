"""
routers/workouts.py - Workout Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles workout session CRUD operations.
"""

import asyncio
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/workouts",
    tags=["Workouts"],
    responses={404: {"description": "Workout not found."}},
)


@router.post(
    "/",
    response_model=schemas.WorkoutResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Log a workout",
)
async def create_workout(
    workout_in: schemas.WorkoutCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    await asyncio.sleep(0)
    workout = models.Workout(
        user_id=current_user.id,
        title=workout_in.title,
        exercise_type=workout_in.exercise_type,
        duration_minutes=workout_in.duration_minutes,
        calories_burned=workout_in.calories_burned,
        notes=workout_in.notes,
        workout_date=workout_in.workout_date,
    )
    db.add(workout)
    db.flush()
    for ex in (workout_in.exercises or []):
        db.add(models.Exercise(workout_id=workout.id, **ex.model_dump()))
    db.commit()
    db.refresh(workout)
    return workout


@router.get(
    "/",
    response_model=List[schemas.WorkoutResponse],
    summary="GET — List my workouts",
)
async def list_workouts(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    exercise_type: Optional[models.ExerciseType] = Query(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    query = db.query(models.Workout).filter(models.Workout.user_id == current_user.id)
    if exercise_type:
        query = query.filter(models.Workout.exercise_type == exercise_type)
    return query.order_by(models.Workout.workout_date.desc()).offset(skip).limit(limit).all()


@router.get(
    "/{workout_id}",
    response_model=schemas.WorkoutResponse,
    summary="GET — Get a workout",
)
async def get_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    workout = db.query(models.Workout).filter(models.Workout.id == workout_id, models.Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found.")
    return workout


@router.put(
    "/{workout_id}",
    response_model=schemas.WorkoutResponse,
    summary="PUT — Replace a workout",
)
async def update_workout(
    workout_id: int,
    updates: schemas.WorkoutUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    workout = db.query(models.Workout).filter(models.Workout.id == workout_id, models.Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found.")
    for field, value in updates.model_dump().items():
        setattr(workout, field, value)
    db.commit()
    db.refresh(workout)
    return workout


@router.patch(
    "/{workout_id}",
    response_model=schemas.WorkoutResponse,
    summary="PATCH — Partially update a workout",
)
async def patch_workout(
    workout_id: int,
    updates: schemas.WorkoutPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    workout = db.query(models.Workout).filter(models.Workout.id == workout_id, models.Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(workout, field, value)
    db.commit()
    db.refresh(workout)
    return workout


@router.delete(
    "/{workout_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a workout",
)
async def delete_workout(
    workout_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    workout = db.query(models.Workout).filter(models.Workout.id == workout_id, models.Workout.user_id == current_user.id).first()
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found.")
    db.delete(workout)
    db.commit()
