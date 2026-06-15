"""
routers/notifications.py - Notification Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles notification retrieval for authenticated users.
"""

import asyncio

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    responses={401: {"description": "Unauthorized"}},
)


@router.get(
    "/",
    response_model=List[schemas.NotificationResponse],
    summary="GET — List my notifications",
)
async def get_notifications(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    await asyncio.sleep(0)
    return (
        db.query(models.Notification)
        .filter(models.Notification.user_id == current_user.id)
        .order_by(models.Notification.created_at.desc())
        .all()
    )
