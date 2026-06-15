"""
routers/advisor_notes.py - Advisor Notes Endpoints
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone

Handles advisor/admin note management.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(
    prefix="/advisor-notes",
    tags=["Advisor Notes"],
    responses={404: {"description": "Note not found."}},
)


@router.post(
    "/",
    response_model=schemas.AdvisorNoteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="POST — Write a note [Advisor/Admin]",
)
async def create_note(
    note_in: schemas.AdvisorNoteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    if not db.query(models.User).filter(models.User.id == note_in.user_id).first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    note = models.AdvisorNote(
        user_id=note_in.user_id,
        advisor_id=current_user.id,
        note=note_in.note,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get(
    "/my-notes",
    response_model=List[schemas.AdvisorNoteResponse],
    summary="GET — Notes written for me",
)
async def my_notes(db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    return db.query(models.AdvisorNote).filter(models.AdvisorNote.user_id == current_user.id).all()


@router.get(
    "/",
    response_model=List[schemas.AdvisorNoteResponse],
    summary="GET — All notes [Advisor/Admin]",
)
async def all_notes(db: Session = Depends(get_db), _: models.User = Depends(auth.get_current_advisor_or_admin)):
    return db.query(models.AdvisorNote).all()


@router.patch(
    "/{note_id}",
    response_model=schemas.AdvisorNoteResponse,
    summary="PATCH — Update a note [Advisor/Admin]",
)
async def patch_note(
    note_id: int,
    updates: schemas.AdvisorNotePatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    note = db.query(models.AdvisorNote).filter(models.AdvisorNote.id == note_id, models.AdvisorNote.advisor_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(note, field, value)
    db.commit()
    db.refresh(note)
    return note


@router.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="DELETE — Remove a note [Advisor/Admin]",
)
async def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_advisor_or_admin),
):
    note = db.query(models.AdvisorNote).filter(models.AdvisorNote.id == note_id, models.AdvisorNote.advisor_id == current_user.id).first()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")
    db.delete(note)
    db.commit()
