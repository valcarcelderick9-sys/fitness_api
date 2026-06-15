"""
routers/users.py - User Management Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles profile and admin user management.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    responses={404: {"description": "User not found."}},
)


@router.get(
    "/me",
    response_model=schemas.UserResponse,
    summary="GET — My profile",
)
async def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


@router.patch(
    "/me",
    response_model=schemas.UserResponse,
    summary="PATCH — Update my profile",
)
async def patch_me(
    updates: schemas.UserPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get(
    "/",
    response_model=List[schemas.UserResponse],
    summary="GET — List all users [Admin]",
)
async def list_users(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    return db.query(models.User).offset(skip).limit(limit).all()


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a user [Admin]",
)
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: models.User = Depends(auth.get_current_admin),
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    db.delete(user)
    db.commit()
