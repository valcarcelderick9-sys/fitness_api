

from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    DateTime, ForeignKey, Text, Enum
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


# ──────────────────────────────────────────
# ENUMS
# ──────────────────────────────────────────

class UserRole(str, enum.Enum):
    admin           = "admin"
    user            = "user"
    fitness_advisor = "fitness_advisor"


class ExerciseType(str, enum.Enum):
    cardio      = "cardio"
    strength    = "strength"
    flexibility = "flexibility"
    hiit        = "hiit"
    sports      = "sports"
    other       = "other"


class GoalStatus(str, enum.Enum):
    active    = "active"
    completed = "completed"
    cancelled = "cancelled"


class SleepQuality(str, enum.Enum):
    poor      = "poor"
    fair      = "fair"
    good      = "good"
    excellent = "excellent"


class PlanStatus(str, enum.Enum):
    draft    = "draft"
    active   = "active"
    archived = "archived"


# ──────────────────────────────────────────
# USER
# ──────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    full_name       = Column(String(100), nullable=False)
    email           = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role            = Column(Enum(UserRole), default=UserRole.user, nullable=False)
    age             = Column(Integer, nullable=True)
    height_cm       = Column(Float, nullable=True)
    is_active       = Column(Boolean, default=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())

    workouts        = relationship("Workout", back_populates="user", cascade="all, delete-orphan")
    nutrition_logs  = relationship("NutritionLog", back_populates="user", cascade="all, delete-orphan")
    progress        = relationship("Progress", back_populates="user", cascade="all, delete-orphan")
    goals           = relationship("FitnessGoal", back_populates="user", cascade="all, delete-orphan")
    sleep_logs      = relationship("SleepLog", back_populates="user", cascade="all, delete-orphan")
    water_logs      = relationship("WaterLog", back_populates="user", cascade="all, delete-orphan")
    notes_received  = relationship("AdvisorNote", foreign_keys="AdvisorNote.user_id", back_populates="user")
    notes_written   = relationship("AdvisorNote", foreign_keys="AdvisorNote.advisor_id", back_populates="advisor")
    plans_assigned  = relationship("WorkoutPlan", foreign_keys="WorkoutPlan.user_id", back_populates="user")
    plans_created   = relationship("WorkoutPlan", foreign_keys="WorkoutPlan.created_by", back_populates="creator")
    notifications   = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


# ──────────────────────────────────────────
# NOTIFICATION
# ──────────────────────────────────────────

class Notification(Base):
    __tablename__ = "notifications"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title      = Column(String(100), nullable=False)
    message    = Column(String(300), nullable=False)
    is_read    = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")


# ──────────────────────────────────────────
# WORKOUT
# ──────────────────────────────────────────

class Workout(Base):
    __tablename__ = "workouts"

    id               = Column(Integer, primary_key=True, index=True)
    user_id          = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title            = Column(String(150), nullable=False)
    exercise_type    = Column(Enum(ExerciseType), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    calories_burned  = Column(Float, nullable=True)
    notes            = Column(Text, nullable=True)
    workout_date     = Column(DateTime(timezone=True), nullable=False)
    created_at       = Column(DateTime(timezone=True), server_default=func.now())
    updated_at       = Column(DateTime(timezone=True), onupdate=func.now())

    user      = relationship("User", back_populates="workouts")
    exercises = relationship("Exercise", back_populates="workout", cascade="all, delete-orphan")


# ──────────────────────────────────────────
# EXERCISE
# ──────────────────────────────────────────

class Exercise(Base):
    __tablename__ = "exercises"

    id               = Column(Integer, primary_key=True, index=True)
    workout_id       = Column(Integer, ForeignKey("workouts.id", ondelete="CASCADE"), nullable=False)
    name             = Column(String(100), nullable=False)
    sets             = Column(Integer, nullable=True)
    reps             = Column(Integer, nullable=True)
    weight_kg        = Column(Float, nullable=True)
    distance_km      = Column(Float, nullable=True)
    duration_seconds = Column(Integer, nullable=True)

    workout = relationship("Workout", back_populates="exercises")


# ──────────────────────────────────────────
# NUTRITION LOG
# ──────────────────────────────────────────

class NutritionLog(Base):
    __tablename__ = "nutrition_logs"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    meal_name  = Column(String(150), nullable=False)
    meal_type  = Column(String(50), nullable=True)   # breakfast, lunch, dinner, snack
    calories   = Column(Float, nullable=False)
    protein_g  = Column(Float, nullable=True)
    carbs_g    = Column(Float, nullable=True)
    fat_g      = Column(Float, nullable=True)
    fiber_g    = Column(Float, nullable=True)
    sugar_g    = Column(Float, nullable=True)
    log_date   = Column(DateTime(timezone=True), nullable=False)
    notes      = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="nutrition_logs")


# ──────────────────────────────────────────
# PROGRESS
# ──────────────────────────────────────────

class Progress(Base):
    __tablename__ = "progress"

    id                  = Column(Integer, primary_key=True, index=True)
    user_id             = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    weight_kg           = Column(Float, nullable=True)
    body_fat_percentage = Column(Float, nullable=True)
    muscle_mass_kg      = Column(Float, nullable=True)
    bmi                 = Column(Float, nullable=True)
    resting_heart_rate  = Column(Integer, nullable=True)
    blood_pressure      = Column(String(20), nullable=True)   # e.g. "120/80"
    notes               = Column(Text, nullable=True)
    record_date         = Column(DateTime(timezone=True), nullable=False)
    created_at          = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="progress")


# ──────────────────────────────────────────
# FITNESS GOAL
# ──────────────────────────────────────────

class FitnessGoal(Base):
    __tablename__ = "fitness_goals"

    id            = Column(Integer, primary_key=True, index=True)
    user_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title         = Column(String(200), nullable=False)
    description   = Column(Text, nullable=True)
    target_value  = Column(Float, nullable=True)
    current_value = Column(Float, nullable=True)
    unit          = Column(String(50), nullable=True)
    status        = Column(Enum(GoalStatus), default=GoalStatus.active)
    deadline      = Column(DateTime(timezone=True), nullable=True)
    created_at    = Column(DateTime(timezone=True), server_default=func.now())
    updated_at    = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="goals")


# ──────────────────────────────────────────
# ADVISOR NOTE
# ──────────────────────────────────────────

class AdvisorNote(Base):
    __tablename__ = "advisor_notes"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    advisor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    note       = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user    = relationship("User", foreign_keys=[user_id], back_populates="notes_received")
    advisor = relationship("User", foreign_keys=[advisor_id], back_populates="notes_written")


# ──────────────────────────────────────────
# WORKOUT PLAN (new)
# ──────────────────────────────────────────

class WorkoutPlan(Base):
    __tablename__ = "workout_plans"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_by  = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title       = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    duration_weeks = Column(Integer, nullable=True)
    status      = Column(Enum(PlanStatus), default=PlanStatus.draft)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())

    user    = relationship("User", foreign_keys=[user_id], back_populates="plans_assigned")
    creator = relationship("User", foreign_keys=[created_by], back_populates="plans_created")


# ──────────────────────────────────────────
# SLEEP LOG (new)
# ──────────────────────────────────────────

class SleepLog(Base):
    __tablename__ = "sleep_logs"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    sleep_date     = Column(DateTime(timezone=True), nullable=False)
    hours_slept    = Column(Float, nullable=False)
    quality        = Column(Enum(SleepQuality), nullable=True)
    notes          = Column(Text, nullable=True)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="sleep_logs")


# ──────────────────────────────────────────
# WATER LOG (new)
# ──────────────────────────────────────────

class WaterLog(Base):
    __tablename__ = "water_logs"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount_ml   = Column(Float, nullable=False)
    log_date    = Column(DateTime(timezone=True), nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="water_logs")