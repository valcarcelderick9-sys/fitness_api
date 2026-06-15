"""
routers/plans.py - Workout Plan Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles workout plan creation and management.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/plans",
    tags=["Workout Plans"],
    responses={404: {"description": "Workout plan not found."}},
)


@router.post(
    "/",
    response_model=schemas.WorkoutPlanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Create a plan [Advisor/Admin]",
)
async def create_plan(
    plan_in: schemas.WorkoutPlanCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    if not db.query(models.User).filter(models.User.id == plan_in.user_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    plan = models.WorkoutPlan(created_by=current_user.id, **plan_in.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.get(
    "/my-plans",
    response_model=List[schemas.WorkoutPlanResponse],
    summary="GET — My assigned plans",
)
async def my_plans(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return db.query(models.WorkoutPlan).filter(models.WorkoutPlan.user_id == current_user.id).all()


@router.get(
    "/",
    response_model=List[schemas.WorkoutPlanResponse],
    summary="GET — All plans [Advisor/Admin]",
)
async def all_plans(db: Session = Depends(get_db), _: models.User = Depends(auth.get_current_advisor_or_admin)):
    return db.query(models.WorkoutPlan).all()


@router.patch(
    "/{plan_id}",
    response_model=schemas.WorkoutPlanResponse,
    summary="PATCH — Update a plan [Advisor/Admin]",
)
async def patch_plan(
    plan_id: int,
    updates: schemas.WorkoutPlanPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    plan = db.query(models.WorkoutPlan).filter(models.WorkoutPlan.id == plan_id, models.WorkoutPlan.created_by == current_user.id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(plan, field, value)
    db.commit()
    db.refresh(plan)
    return plan


@router.delete(
    "/{plan_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a plan [Advisor/Admin]",
)
async def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    plan = db.query(models.WorkoutPlan).filter(models.WorkoutPlan.id == plan_id, models.WorkoutPlan.created_by == current_user.id).first()
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")
    db.delete(plan)
    db.commit()
