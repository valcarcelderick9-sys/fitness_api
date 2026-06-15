"""
routers/progress.py - Progress Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles progress tracking CRUD operations.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/progress",
    tags=["Progress"],
    responses={404: {"description": "Progress record not found."}},
)


@router.post(
    "/",
    response_model=schemas.ProgressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Record progress",
)
async def create_progress(
    prog_in: schemas.ProgressCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    record = models.Progress(user_id=current_user.id, **prog_in.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)

    await auth.create_notification(
        db=db,
        user_id=current_user.id,
        title="Progress Logged",
        message=f"Your progress for {record.record_date.date()} has been recorded successfully."
    )
    return record


@router.get(
    "/",
    response_model=List[schemas.ProgressResponse],
    summary="GET — List my progress",
)
async def list_progress(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return (
        db.query(models.Progress)
        .filter(models.Progress.user_id == current_user.id)
        .order_by(models.Progress.record_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get(
    "/{record_id}",
    response_model=schemas.ProgressResponse,
    summary="GET — Get a progress record",
)
async def get_progress(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    record = db.query(models.Progress).filter(models.Progress.id == record_id, models.Progress.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Progress record not found.")
    return record


@router.put(
    "/{record_id}",
    response_model=schemas.ProgressResponse,
    summary="PUT — Replace a progress record",
)
async def update_progress(
    record_id: int,
    updates: schemas.ProgressUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    record = db.query(models.Progress).filter(models.Progress.id == record_id, models.Progress.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Progress record not found.")
    for field, value in updates.model_dump().items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.patch(
    "/{record_id}",
    response_model=schemas.ProgressResponse,
    summary="PATCH — Partially update a progress record",
)
async def patch_progress(
    record_id: int,
    updates: schemas.ProgressPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    record = db.query(models.Progress).filter(models.Progress.id == record_id, models.Progress.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Progress record not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a progress record",
)
async def delete_progress(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    record = db.query(models.Progress).filter(models.Progress.id == record_id, models.Progress.user_id == current_user.id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Progress record not found.")
    db.delete(record)
    db.commit()
