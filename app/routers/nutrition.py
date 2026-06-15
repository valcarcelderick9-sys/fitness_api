"""
routers/nutrition.py - Nutrition Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles nutrition log CRUD operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/nutrition",
    tags=["Nutrition"],
    responses={404: {"description": "Nutrition log not found."}},
)


@router.post(
    "/",
    response_model=schemas.NutritionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Log a meal",
)
async def create_nutrition_log(
    log_in: schemas.NutritionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = models.NutritionLog(user_id=current_user.id, **log_in.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get(
    "/",
    response_model=List[schemas.NutritionResponse],
    summary="GET — List my nutrition logs",
)
async def list_nutrition_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    meal_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    query = db.query(models.NutritionLog).filter(models.NutritionLog.user_id == current_user.id)
    if meal_type:
        query = query.filter(models.NutritionLog.meal_type == meal_type)
    return query.order_by(models.NutritionLog.log_date.desc()).offset(skip).limit(limit).all()


@router.get(
    "/{log_id}",
    response_model=schemas.NutritionResponse,
    summary="GET — Get a nutrition log",
)
async def get_nutrition_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.NutritionLog).filter(models.NutritionLog.id == log_id, models.NutritionLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nutrition log not found.")
    return log


@router.put(
    "/{log_id}",
    response_model=schemas.NutritionResponse,
    summary="PUT — Replace a nutrition log",
)
async def update_nutrition_log(
    log_id: int,
    updates: schemas.NutritionUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.NutritionLog).filter(models.NutritionLog.id == log_id, models.NutritionLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nutrition log not found.")
    for field, value in updates.model_dump().items():
        setattr(log, field, value)
    db.commit()
    db.refresh(log)
    return log


@router.patch(
    "/{log_id}",
    response_model=schemas.NutritionResponse,
    summary="PATCH — Partially update a nutrition log",
)
async def patch_nutrition_log(
    log_id: int,
    updates: schemas.NutritionPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.NutritionLog).filter(models.NutritionLog.id == log_id, models.NutritionLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nutrition log not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(log, field, value)
    db.commit()
    db.refresh(log)
    return log


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a nutrition log",
)
async def delete_nutrition_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.NutritionLog).filter(models.NutritionLog.id == log_id, models.NutritionLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Nutrition log not found.")
    db.delete(log)
    db.commit()
