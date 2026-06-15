"""
routers/water.py - Water Intake Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles water intake log CRUD operations.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/water",
    tags=["Water Intake"],
    responses={404: {"description": "Water log not found."}},
)


@router.post(
    "/",
    response_model=schemas.WaterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Log water intake",
)
async def create_water(
    water_in: schemas.WaterCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = models.WaterLog(user_id=current_user.id, **water_in.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get(
    "/",
    response_model=List[schemas.WaterResponse],
    summary="GET — List my water logs",
)
async def list_water(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.WaterLog)
        .filter(models.WaterLog.user_id == current_user.id)
        .order_by(models.WaterLog.log_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.patch(
    "/{log_id}",
    response_model=schemas.WaterResponse,
    summary="PATCH — Update a water log",
)
async def patch_water(
    log_id: int,
    updates: schemas.WaterPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.WaterLog).filter(models.WaterLog.id == log_id, models.WaterLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Water log not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(log, field, value)
    db.commit()
    db.refresh(log)
    return log


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a water log",
)
async def delete_water(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.WaterLog).filter(models.WaterLog.id == log_id, models.WaterLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Water log not found.")
    db.delete(log)
    db.commit()
