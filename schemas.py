from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class PrimeDailyLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    log_date_dt: Any
    weight_kg: Optional[float]=None
    protein_g: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    sleep_hrs: Optional[float]=None
    measurements_json: Optional[str]=None
    progress_photo_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeDailyLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    log_date_dt: Any
    weight_kg: Optional[float]=None
    protein_g: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    sleep_hrs: Optional[float]=None
    measurements_json: Optional[str]=None
    progress_photo_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrimeEquipment(BaseModel):
    user_id: Optional[Union[int, float]]=None
    equipment_name: str
    is_available_flg: Optional[Union[int, float]]=None
    category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeEquipment(BaseModel):
    user_id: Optional[Union[int, float]]=None
    equipment_name: str
    is_available_flg: Optional[Union[int, float]]=None
    category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrimeGamificationState(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_xp: Optional[Union[int, float]]=None
    current_level: Optional[Union[int, float]]=None
    league_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    streak_shields_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    achievements_json: Optional[str]=None
    badges_json: Optional[str]=None
    crown_count: Optional[Union[int, float]]=None
    prime_mode_unlocked_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeGamificationState(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_xp: Optional[Union[int, float]]=None
    current_level: Optional[Union[int, float]]=None
    league_tier: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    streak_shields_count: Optional[Union[int, float]]=None
    last_active_date_dt: Optional[Any]=None
    achievements_json: Optional[str]=None
    badges_json: Optional[str]=None
    crown_count: Optional[Union[int, float]]=None
    prime_mode_unlocked_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrimeMissions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mission_type: str
    title: str
    description: Optional[str]=None
    target_quantity: Optional[Union[int, float]]=None
    current_quantity: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    badge_reward: Optional[str]=None
    status: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeMissions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mission_type: str
    title: str
    description: Optional[str]=None
    target_quantity: Optional[Union[int, float]]=None
    current_quantity: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    badge_reward: Optional[str]=None
    status: Optional[str]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrimeProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    dob_dt: Any
    gender: str
    height_cm: Optional[Union[int, float]]=None
    weight_kg: Optional[float]=None
    goal_type: str
    workout_location: Optional[str]=None
    estimated_body_fat_pct: Optional[float]=None
    transformation_plan_json: Optional[str]=None
    onboarding_completed_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    dob_dt: Any
    gender: str
    height_cm: Optional[Union[int, float]]=None
    weight_kg: Optional[float]=None
    goal_type: str
    workout_location: Optional[str]=None
    estimated_body_fat_pct: Optional[float]=None
    transformation_plan_json: Optional[str]=None
    onboarding_completed_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PrimeWorkoutSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_date_dt: Any
    start_time_dt: Optional[Any]=None
    end_time_dt: Optional[Any]=None
    duration_mins: Optional[Union[int, float]]=None
    total_xp_earned: Optional[Union[int, float]]=None
    workout_data_json: Optional[str]=None
    completed_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPrimeWorkoutSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    session_date_dt: Any
    start_time_dt: Optional[Any]=None
    end_time_dt: Optional[Any]=None
    duration_mins: Optional[Union[int, float]]=None
    total_xp_earned: Optional[Union[int, float]]=None
    workout_data_json: Optional[str]=None
    completed_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPrimeProfiles(BaseModel):
    user_id: Optional[int]=None
    dob_dt: str = Field(..., max_length=100)
    gender: str = Field(..., max_length=20)
    height_cm: Optional[int]=None
    weight_kg: Optional[Any]=None
    goal_type: str = Field(..., max_length=50)
    workout_location: Optional[str]=None
    estimated_body_fat_pct: Optional[Any]=None
    transformation_plan_json: Optional[str]=None
    onboarding_completed_flg: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrimeEquipment(BaseModel):
    user_id: Optional[int]=None
    equipment_name: str = Field(..., max_length=100)
    is_available_flg: Optional[int]=None
    category: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrimeWorkoutSessions(BaseModel):
    user_id: Optional[int]=None
    session_date_dt: str = Field(..., max_length=100)
    start_time_dt: Optional[str]=None
    end_time_dt: Optional[str]=None
    duration_mins: Optional[int]=None
    total_xp_earned: Optional[int]=None
    workout_data_json: Optional[str]=None
    completed_flg: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrimeGamificationState(BaseModel):
    user_id: Optional[int]=None
    current_xp: Optional[int]=None
    current_level: Optional[int]=None
    league_tier: Optional[str]=None
    streak_count: Optional[int]=None
    streak_shields_count: Optional[int]=None
    last_active_date_dt: Optional[str]=None
    achievements_json: Optional[str]=None
    badges_json: Optional[str]=None
    crown_count: Optional[int]=None
    prime_mode_unlocked_flg: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeGamificationStateId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    current_xp: Optional[int]=None
    current_level: Optional[int]=None
    league_tier: Optional[str]=None
    streak_count: Optional[int]=None
    streak_shields_count: Optional[int]=None
    last_active_date_dt: Optional[str]=None
    achievements_json: Optional[str]=None
    badges_json: Optional[str]=None
    crown_count: Optional[int]=None
    prime_mode_unlocked_flg: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeEquipmentId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    equipment_name: str = Field(..., max_length=100)
    is_available_flg: Optional[Union[int, float]]=None
    category: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeWorkoutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    session_date_dt: str = Field(..., max_length=100)
    start_time_dt: Optional[str]=None
    end_time_dt: Optional[str]=None
    duration_mins: Optional[Union[int, float]]=None
    total_xp_earned: Optional[Union[int, float]]=None
    workout_data_json: Optional[str]=None
    completed_flg: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    dob_dt: str = Field(..., max_length=100)
    gender: str = Field(..., max_length=20)
    height_cm: Optional[int]=None
    weight_kg: Optional[Any]=None
    goal_type: str = Field(..., max_length=50)
    workout_location: Optional[str]=None
    estimated_body_fat_pct: Optional[Any]=None
    transformation_plan_json: Optional[str]=None
    onboarding_completed_flg: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrimeMissions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    mission_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    target_quantity: Optional[Union[int, float]]=None
    current_quantity: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    badge_reward: Optional[str]=None
    status: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeMissionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    mission_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    target_quantity: Optional[Union[int, float]]=None
    current_quantity: Optional[Union[int, float]]=None
    xp_reward: Optional[Union[int, float]]=None
    badge_reward: Optional[str]=None
    status: Optional[str]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPrimeDailyLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    log_date_dt: str = Field(..., max_length=100)
    weight_kg: Optional[Any]=None
    protein_g: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    sleep_hrs: Optional[Any]=None
    measurements_json: Optional[str]=None
    progress_photo_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPrimeDailyLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    log_date_dt: str = Field(..., max_length=100)
    weight_kg: Optional[Any]=None
    protein_g: Optional[Union[int, float]]=None
    water_ml: Optional[Union[int, float]]=None
    sleep_hrs: Optional[Any]=None
    measurements_json: Optional[str]=None
    progress_photo_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPrimeGamificationStateIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_gamification_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrimeEquipmentIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_equipment_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrimeWorkoutSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_workout_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrimeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeGamificationStateIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_gamification_state_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeEquipmentIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_equipment_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeWorkoutSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_workout_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrimeMissionsIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_missions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeMissionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_missions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPrimeDailyLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_prime_daily_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePrimeDailyLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_prime_daily_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
