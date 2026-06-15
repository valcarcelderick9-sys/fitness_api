"""
schemas.py - Pydantic Schemas
Fitness Tracker API | PROG315 - Object-Oriented Programming 2
Limkokwing University of Creative Technology, Sierra Leone
"""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from models import ExerciseType, UserRole, GoalStatus, SleepQuality, PlanStatus


# ══════════════════════════════════════════
# AUTH
# ══════════════════════════════════════════

class Token(BaseModel):
    access_token: str
    token_type:   str


# ══════════════════════════════════════════
# USER
# ══════════════════════════════════════════

class UserCreate(BaseModel):
    full_name:  str      = Field(..., example="Amadu Bah")
    email:      EmailStr = Field(..., example="amadu@example.com")
    password:   str      = Field(..., min_length=8, example="StrongPass1!")
    role:       UserRole = Field(UserRole.user, example="user")
    age:        Optional[int]   = Field(None, ge=1, le=120, example=25)
    height_cm:  Optional[float] = Field(None, ge=50, le=300, example=175.0)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit.")
        return v


class UserPatch(BaseModel):
    full_name:  Optional[str]      = None
    email:      Optional[EmailStr] = None
    age:        Optional[int]      = Field(None, ge=1, le=120)
    height_cm:  Optional[float]    = Field(None, ge=50, le=300)
    is_active:  Optional[bool]     = None


class UserResponse(BaseModel):
    id:         int
    full_name:  str
    email:      EmailStr
    role:       UserRole
    age:        Optional[int]
    height_cm:  Optional[float]
    is_active:  bool
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# EXERCISE
# ══════════════════════════════════════════

class ExerciseCreate(BaseModel):
    name:             str             = Field(..., example="Bench Press")
    sets:             Optional[int]   = Field(None, ge=1, example=3)
    reps:             Optional[int]   = Field(None, ge=1, example=12)
    weight_kg:        Optional[float] = Field(None, ge=0, example=60.0)
    distance_km:      Optional[float] = Field(None, ge=0, example=5.0)
    duration_seconds: Optional[int]   = Field(None, ge=0, example=300)


class ExerciseResponse(ExerciseCreate):
    id:         int
    workout_id: int
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# WORKOUT
# ══════════════════════════════════════════

class WorkoutCreate(BaseModel):
    title:            str                        = Field(..., example="Morning Run")
    exercise_type:    ExerciseType               = Field(..., example="cardio")
    duration_minutes: int                        = Field(..., ge=1, le=600, example=45)
    calories_burned:  Optional[float]            = Field(None, ge=0, example=350.0)
    notes:            Optional[str]              = Field(None, example="Felt great!")
    workout_date:     datetime                   = Field(..., example="2026-06-01T07:00:00")
    exercises:        Optional[List[ExerciseCreate]] = []


class WorkoutUpdate(BaseModel):
    title:            str             = Field(..., example="Evening Gym")
    exercise_type:    ExerciseType    = Field(..., example="strength")
    duration_minutes: int             = Field(..., ge=1, le=600, example=60)
    calories_burned:  Optional[float] = Field(None, ge=0, example=400.0)
    notes:            Optional[str]   = None
    workout_date:     datetime        = Field(..., example="2026-06-01T18:00:00")


class WorkoutPatch(BaseModel):
    title:            Optional[str]           = None
    exercise_type:    Optional[ExerciseType]  = None
    duration_minutes: Optional[int]           = Field(None, ge=1, le=600)
    calories_burned:  Optional[float]         = Field(None, ge=0)
    notes:            Optional[str]           = None
    workout_date:     Optional[datetime]      = None


class WorkoutResponse(BaseModel):
    id:               int
    user_id:          int
    title:            str
    exercise_type:    ExerciseType
    duration_minutes: int
    calories_burned:  Optional[float]
    notes:            Optional[str]
    workout_date:     datetime
    created_at:       datetime
    exercises:        List[ExerciseResponse] = []
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# NUTRITION
# ══════════════════════════════════════════

class NutritionCreate(BaseModel):
    meal_name:  str             = Field(..., example="Grilled Chicken & Rice")
    meal_type:  Optional[str]   = Field(None, example="lunch")
    calories:   float           = Field(..., ge=0, example=520.0)
    protein_g:  Optional[float] = Field(None, ge=0, example=45.0)
    carbs_g:    Optional[float] = Field(None, ge=0, example=60.0)
    fat_g:      Optional[float] = Field(None, ge=0, example=12.0)
    fiber_g:    Optional[float] = Field(None, ge=0, example=5.0)
    sugar_g:    Optional[float] = Field(None, ge=0, example=3.0)
    log_date:   datetime        = Field(..., example="2026-06-01T12:30:00")
    notes:      Optional[str]   = None


class NutritionUpdate(BaseModel):
    meal_name:  str             = Field(..., example="Jollof Rice")
    meal_type:  Optional[str]   = Field(None, example="dinner")
    calories:   float           = Field(..., ge=0, example=600.0)
    protein_g:  Optional[float] = Field(None, ge=0)
    carbs_g:    Optional[float] = Field(None, ge=0)
    fat_g:      Optional[float] = Field(None, ge=0)
    fiber_g:    Optional[float] = Field(None, ge=0)
    sugar_g:    Optional[float] = Field(None, ge=0)
    log_date:   datetime        = Field(..., example="2026-06-01T13:00:00")
    notes:      Optional[str]   = None


class NutritionPatch(BaseModel):
    meal_name:  Optional[str]      = None
    meal_type:  Optional[str]      = None
    calories:   Optional[float]    = Field(None, ge=0)
    protein_g:  Optional[float]    = Field(None, ge=0)
    carbs_g:    Optional[float]    = Field(None, ge=0)
    fat_g:      Optional[float]    = Field(None, ge=0)
    fiber_g:    Optional[float]    = Field(None, ge=0)
    sugar_g:    Optional[float]    = Field(None, ge=0)
    log_date:   Optional[datetime] = None
    notes:      Optional[str]      = None


class NutritionResponse(BaseModel):
    id:        int
    user_id:   int
    meal_name: str
    meal_type: Optional[str]
    calories:  float
    protein_g: Optional[float]
    carbs_g:   Optional[float]
    fat_g:     Optional[float]
    fiber_g:   Optional[float]
    sugar_g:   Optional[float]
    log_date:  datetime
    notes:     Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# PROGRESS
# ══════════════════════════════════════════

class ProgressCreate(BaseModel):
    weight_kg:           Optional[float] = Field(None, ge=0, le=500, example=72.5)
    body_fat_percentage: Optional[float] = Field(None, ge=0, le=100, example=18.0)
    muscle_mass_kg:      Optional[float] = Field(None, ge=0, example=35.0)
    bmi:                 Optional[float] = Field(None, ge=0, example=22.4)
    resting_heart_rate:  Optional[int]   = Field(None, ge=20, le=250, example=68)
    blood_pressure:      Optional[str]   = Field(None, example="120/80")
    notes:               Optional[str]   = None
    record_date:         datetime        = Field(..., example="2026-06-01T08:00:00")


class ProgressUpdate(BaseModel):
    weight_kg:           Optional[float] = Field(None, ge=0, le=500)
    body_fat_percentage: Optional[float] = Field(None, ge=0, le=100)
    muscle_mass_kg:      Optional[float] = Field(None, ge=0)
    bmi:                 Optional[float] = Field(None, ge=0)
    resting_heart_rate:  Optional[int]   = Field(None, ge=20, le=250)
    blood_pressure:      Optional[str]   = None
    notes:               Optional[str]   = None
    record_date:         datetime        = Field(..., example="2026-06-01T08:00:00")


class ProgressPatch(BaseModel):
    weight_kg:           Optional[float]    = Field(None, ge=0, le=500)
    body_fat_percentage: Optional[float]    = Field(None, ge=0, le=100)
    muscle_mass_kg:      Optional[float]    = Field(None, ge=0)
    bmi:                 Optional[float]    = Field(None, ge=0)
    resting_heart_rate:  Optional[int]      = Field(None, ge=20, le=250)
    blood_pressure:      Optional[str]      = None
    notes:               Optional[str]      = None
    record_date:         Optional[datetime] = None


class ProgressResponse(BaseModel):
    id:                  int
    user_id:             int
    weight_kg:           Optional[float]
    body_fat_percentage: Optional[float]
    muscle_mass_kg:      Optional[float]
    bmi:                 Optional[float]
    resting_heart_rate:  Optional[int]
    blood_pressure:      Optional[str]
    notes:               Optional[str]
    record_date:         datetime
    created_at:          datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# FITNESS GOAL
# ══════════════════════════════════════════

class GoalCreate(BaseModel):
    title:         str             = Field(..., example="Lose 5kg in 2 months")
    description:   Optional[str]   = Field(None, example="Cardio 4x per week")
    target_value:  Optional[float] = Field(None, example=65.0)
    current_value: Optional[float] = Field(None, example=72.5)
    unit:          Optional[str]   = Field(None, example="kg")
    deadline:      Optional[datetime] = Field(None, example="2026-08-01T00:00:00")


class GoalPatch(BaseModel):
    title:         Optional[str]       = None
    description:   Optional[str]       = None
    target_value:  Optional[float]     = None
    current_value: Optional[float]     = None
    unit:          Optional[str]       = None
    status:        Optional[GoalStatus]= None
    deadline:      Optional[datetime]  = None


class GoalResponse(BaseModel):
    id:            int
    user_id:       int
    title:         str
    description:   Optional[str]
    target_value:  Optional[float]
    current_value: Optional[float]
    unit:          Optional[str]
    status:        GoalStatus
    deadline:      Optional[datetime]
    created_at:    datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# ADVISOR NOTE
# ══════════════════════════════════════════

class AdvisorNoteCreate(BaseModel):
    user_id: int = Field(..., example=2)
    note:    str = Field(..., min_length=5, example="Increase protein intake.")


class AdvisorNotePatch(BaseModel):
    note: Optional[str] = None


class AdvisorNoteResponse(BaseModel):
    id:         int
    user_id:    int
    advisor_id: int
    note:       str
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# NOTIFICATION
# ══════════════════════════════════════════
class NotificationResponse(BaseModel):
    id:         int
    user_id:    int
    title:      str
    message:    str
    is_read:    bool
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# WORKOUT PLAN
# ══════════════════════════════════════════

class WorkoutPlanCreate(BaseModel):
    user_id:        int            = Field(..., example=2)
    title:          str            = Field(..., example="8-Week Strength Program")
    description:    Optional[str]  = Field(None, example="Progressive overload plan")
    duration_weeks: Optional[int]  = Field(None, ge=1, le=52, example=8)


class WorkoutPlanPatch(BaseModel):
    title:          Optional[str]         = None
    description:    Optional[str]         = None
    duration_weeks: Optional[int]         = Field(None, ge=1, le=52)
    status:         Optional[PlanStatus]  = None


class WorkoutPlanResponse(BaseModel):
    id:             int
    user_id:        int
    created_by:     int
    title:          str
    description:    Optional[str]
    duration_weeks: Optional[int]
    status:         PlanStatus
    created_at:     datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# SLEEP LOG
# ══════════════════════════════════════════

class SleepCreate(BaseModel):
    sleep_date:  datetime      = Field(..., example="2026-06-01T22:00:00")
    hours_slept: float         = Field(..., ge=0, le=24, example=7.5)
    quality:     Optional[SleepQuality] = Field(None, example="good")
    notes:       Optional[str] = None


class SleepPatch(BaseModel):
    sleep_date:  Optional[datetime]      = None
    hours_slept: Optional[float]         = Field(None, ge=0, le=24)
    quality:     Optional[SleepQuality]  = None
    notes:       Optional[str]           = None


class SleepResponse(BaseModel):
    id:          int
    user_id:     int
    sleep_date:  datetime
    hours_slept: float
    quality:     Optional[SleepQuality]
    notes:       Optional[str]
    created_at:  datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# WATER LOG
# ══════════════════════════════════════════

class WaterCreate(BaseModel):
    amount_ml: float    = Field(..., ge=0, le=5000, example=500.0)
    log_date:  datetime = Field(..., example="2026-06-01T09:00:00")


class WaterPatch(BaseModel):
    amount_ml: Optional[float]    = Field(None, ge=0, le=5000)
    log_date:  Optional[datetime] = None


class WaterResponse(BaseModel):
    id:        int
    user_id:   int
    amount_ml: float
    log_date:  datetime
    created_at: datetime
    model_config = {"from_attributes": True}


# ══════════════════════════════════════════
# SUMMARY
# ══════════════════════════════════════════

class FitnessSummary(BaseModel):
    total_workouts:          int
    total_workout_minutes:   int
    total_calories_burned:   float
    total_nutrition_logs:    int
    total_calories_consumed: float
    total_water_ml_today:    float
    avg_sleep_hours:         float
    latest_weight_kg:        Optional[float]
    latest_bmi:              Optional[float]
    active_goals:            int