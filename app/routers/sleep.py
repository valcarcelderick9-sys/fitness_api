"""
routers/sleep.py - Sleep Tracking Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles sleep log CRUD operations.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/sleep",
    tags=["Sleep Tracking"],
    responses={404: {"description": "Sleep log not found."}},
)


@router.post(
    "/",
    response_model=schemas.SleepResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Log sleep",
)
async def create_sleep(
    sleep_in: schemas.SleepCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = models.SleepLog(user_id=current_user.id, **sleep_in.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


@router.get(
    "/",
    response_model=List[schemas.SleepResponse],
    summary="GET — List my sleep logs",
)
async def list_sleep(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.SleepLog)
        .filter(models.SleepLog.user_id == current_user.id)
        .order_by(models.SleepLog.sleep_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.patch(
    "/{log_id}",
    response_model=schemas.SleepResponse,
    summary="PATCH — Update a sleep log",
)
async def patch_sleep(
    log_id: int,
    updates: schemas.SleepPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.SleepLog).filter(models.SleepLog.id == log_id, models.SleepLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sleep log not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(log, field, value)
    db.commit()
    db.refresh(log)
    return log


@router.delete(
    "/{log_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a sleep log",
)
async def delete_sleep(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    log = db.query(models.SleepLog).filter(models.SleepLog.id == log_id, models.SleepLog.user_id == current_user.id).first()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sleep log not found.")
    db.delete(log)
    db.commit()
