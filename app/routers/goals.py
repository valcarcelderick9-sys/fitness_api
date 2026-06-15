"""
routers/goals.py - Fitness Goal Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles fitness goal CRUD operations.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/goals",
    tags=["Fitness Goals"],
    responses={404: {"description": "Goal not found."}},
)


@router.post(
    "/",
    response_model=schemas.GoalResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Create a goal",
)
async def create_goal(
    goal_in: schemas.GoalCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    goal = models.FitnessGoal(user_id=current_user.id, **goal_in.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


@router.put(
    "/{goal_id}/complete",
    response_model=schemas.GoalResponse,
    summary="PUT — Mark a goal complete",
)
async def complete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    goal = db.query(models.FitnessGoal).filter(
        models.FitnessGoal.id == goal_id,
        models.FitnessGoal.user_id == current_user.id,
    ).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found.")

    goal.status = models.GoalStatus.completed
    db.commit()
    db.refresh(goal)

    await auth.create_notification(
        db=db,
        user_id=current_user.id,
        title="Goal Completed 🎉",
        message=f"Congratulations! You successfully completed your goal '{goal.title}'. Keep up the great work!"
    )
    return goal


@router.get(
    "/",
    response_model=List[schemas.GoalResponse],
    summary="GET — List my goals",
)
async def list_goals(
    status: Optional[models.GoalStatus] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    query = db.query(models.FitnessGoal).filter(models.FitnessGoal.user_id == current_user.id)
    if status:
        query = query.filter(models.FitnessGoal.status == status)
    return query.all()


@router.get(
    "/{goal_id}",
    response_model=schemas.GoalResponse,
    summary="GET — Get a goal",
)
async def get_goal(goal_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    goal = db.query(models.FitnessGoal).filter(models.FitnessGoal.id == goal_id, models.FitnessGoal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found.")
    return goal


@router.patch(
    "/{goal_id}",
    response_model=schemas.GoalResponse,
    summary="PATCH — Update a goal",
)
async def patch_goal(
    goal_id: int,
    updates: schemas.GoalPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    goal = db.query(models.FitnessGoal).filter(models.FitnessGoal.id == goal_id, models.FitnessGoal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(goal, field, value)
    db.commit()
    db.refresh(goal)
    return goal


@router.delete(
    "/{goal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a goal",
)
async def delete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    goal = db.query(models.FitnessGoal).filter(models.FitnessGoal.id == goal_id, models.FitnessGoal.user_id == current_user.id).first()
    if not goal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Goal not found.")
    db.delete(goal)
    db.commit()
