from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
import auth
import models
import schemas

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=schemas.UserResponse, status_code=201, summary="Register a new account")
async def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user_in.email).first():
        raise HTTPException(status_code=409, detail="Email already registered.")
    new_user = models.User(
        full_name=user_in.full_name,
        email=user_in.email,
        hashed_password=auth.hash_password(user_in.password),
        role=user_in.role,
        age=user_in.age,
        height_cm=user_in.height_cm,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # ── Welcome notification on register ──────────────────
    await auth.create_notification(
        db=db,
        user_id=new_user.id,
        title="Welcome!",
        message=f"Welcome to Fitness Tracker, {new_user.full_name}! Your account has been created successfully.",
    )
    # ──────────────────────────────────────────────────────

    return new_user


@router.post("/login", response_model=schemas.Token, summary="Login and get JWT token")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # ── Login notification ─────────────────────────────────
    await auth.create_notification(
        db=db,
        user_id=user.id,
        title="New Login",
        message=f"Welcome back, {user.full_name}! You logged in successfully.",
    )
    # ──────────────────────────────────────────────────────

    token = auth.create_access_token({"sub": user.email})
    return {"access_token": token, "token_type": "bearer"}