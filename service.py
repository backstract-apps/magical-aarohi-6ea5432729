from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """n6ZIPdird3w6-cySKa3UKh0cihPKVPhGEUuTr9rOd5s="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_prime_daily_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeDailyLogs)

    prime_daily_logs_all = query.all()
    prime_daily_logs_all = (
        [new_data.to_dict() for new_data in prime_daily_logs_all]
        if prime_daily_logs_all
        else prime_daily_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_daily_logs_all": prime_daily_logs_all},
    }
    return res


async def get_prime_missions(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeMissions)

    prime_missions_all = query.all()
    prime_missions_all = (
        [new_data.to_dict() for new_data in prime_missions_all]
        if prime_missions_all
        else prime_missions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_missions_all": prime_missions_all},
    }
    return res


async def get_prime_gamification_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeGamificationState)
    query = query.filter(and_(models.PrimeGamificationState.id == id))

    prime_gamification_state_one = query.first()

    prime_gamification_state_one = (
        (
            prime_gamification_state_one.to_dict()
            if hasattr(prime_gamification_state_one, "to_dict")
            else vars(prime_gamification_state_one)
        )
        if prime_gamification_state_one
        else prime_gamification_state_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_gamification_state_one": prime_gamification_state_one},
    }
    return res


async def post_prime_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    dob_dt: str = convert_to_datetime(raw_data.dob_dt)
    gender: str = raw_data.gender
    height_cm: Union[int, float] = raw_data.height_cm
    weight_kg: float = raw_data.weight_kg
    goal_type: str = raw_data.goal_type
    workout_location: str = raw_data.workout_location
    estimated_body_fat_pct: float = raw_data.estimated_body_fat_pct
    transformation_plan_json: str = raw_data.transformation_plan_json
    onboarding_completed_flg: Union[int, float] = raw_data.onboarding_completed_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "dob_dt": dob_dt,
        "gender": gender,
        "user_id": user_id,
        "goal_type": goal_type,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "workout_location": workout_location,
        "estimated_body_fat_pct": estimated_body_fat_pct,
        "onboarding_completed_flg": onboarding_completed_flg,
        "transformation_plan_json": transformation_plan_json,
    }
    new_prime_profiles = models.PrimeProfiles(**record_to_be_added)
    db.add(new_prime_profiles)
    db.commit()
    db.refresh(new_prime_profiles)
    prime_profiles_inserted_record = new_prime_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_profiles_inserted_record": prime_profiles_inserted_record},
    }
    return res


async def get_prime_equipment(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeEquipment)

    prime_equipment_all = query.all()
    prime_equipment_all = (
        [new_data.to_dict() for new_data in prime_equipment_all]
        if prime_equipment_all
        else prime_equipment_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_equipment_all": prime_equipment_all},
    }
    return res


async def get_prime_equipment_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeEquipment)
    query = query.filter(and_(models.PrimeEquipment.id == id))

    prime_equipment_one = query.first()

    prime_equipment_one = (
        (
            prime_equipment_one.to_dict()
            if hasattr(prime_equipment_one, "to_dict")
            else vars(prime_equipment_one)
        )
        if prime_equipment_one
        else prime_equipment_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_equipment_one": prime_equipment_one},
    }
    return res


async def post_prime_equipment(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeEquipment,
):
    user_id: Union[int, float] = raw_data.user_id
    equipment_name: str = raw_data.equipment_name
    is_available_flg: Union[int, float] = raw_data.is_available_flg
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "category": category,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "equipment_name": equipment_name,
        "is_available_flg": is_available_flg,
    }
    new_prime_equipment = models.PrimeEquipment(**record_to_be_added)
    db.add(new_prime_equipment)
    db.commit()
    db.refresh(new_prime_equipment)
    prime_equipment_inserted_record = new_prime_equipment.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_equipment_inserted_record": prime_equipment_inserted_record},
    }
    return res


async def post_prime_workout_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeWorkoutSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_mins: Union[int, float] = raw_data.duration_mins
    total_xp_earned: Union[int, float] = raw_data.total_xp_earned
    workout_data_json: str = raw_data.workout_data_json
    completed_flg: Union[int, float] = raw_data.completed_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "end_time_dt": end_time_dt,
        "completed_flg": completed_flg,
        "created_at_dt": created_at_dt,
        "duration_mins": duration_mins,
        "start_time_dt": start_time_dt,
        "updated_at_dt": updated_at_dt,
        "session_date_dt": session_date_dt,
        "total_xp_earned": total_xp_earned,
        "workout_data_json": workout_data_json,
    }
    new_prime_workout_sessions = models.PrimeWorkoutSessions(**record_to_be_added)
    db.add(new_prime_workout_sessions)
    db.commit()
    db.refresh(new_prime_workout_sessions)
    prime_workout_sessions_inserted_record = new_prime_workout_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "prime_workout_sessions_inserted_record": prime_workout_sessions_inserted_record
        },
    }
    return res


async def get_prime_workout_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeWorkoutSessions)

    prime_workout_sessions_all = query.all()
    prime_workout_sessions_all = (
        [new_data.to_dict() for new_data in prime_workout_sessions_all]
        if prime_workout_sessions_all
        else prime_workout_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_workout_sessions_all": prime_workout_sessions_all},
    }
    return res


async def get_prime_workout_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeWorkoutSessions)
    query = query.filter(and_(models.PrimeWorkoutSessions.id == id))

    prime_workout_sessions_one = query.first()

    prime_workout_sessions_one = (
        (
            prime_workout_sessions_one.to_dict()
            if hasattr(prime_workout_sessions_one, "to_dict")
            else vars(prime_workout_sessions_one)
        )
        if prime_workout_sessions_one
        else prime_workout_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_workout_sessions_one": prime_workout_sessions_one},
    }
    return res


async def get_prime_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeProfiles)

    prime_profiles_all = query.all()
    prime_profiles_all = (
        [new_data.to_dict() for new_data in prime_profiles_all]
        if prime_profiles_all
        else prime_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_profiles_all": prime_profiles_all},
    }
    return res


async def get_prime_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeProfiles)
    query = query.filter(and_(models.PrimeProfiles.id == id))

    prime_profiles_one = query.first()

    prime_profiles_one = (
        (
            prime_profiles_one.to_dict()
            if hasattr(prime_profiles_one, "to_dict")
            else vars(prime_profiles_one)
        )
        if prime_profiles_one
        else prime_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_profiles_one": prime_profiles_one},
    }
    return res


async def get_prime_gamification_state(
    request: Request,
    db: Session,
):

    query = db.query(models.PrimeGamificationState)

    prime_gamification_state_all = query.all()
    prime_gamification_state_all = (
        [new_data.to_dict() for new_data in prime_gamification_state_all]
        if prime_gamification_state_all
        else prime_gamification_state_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_gamification_state_all": prime_gamification_state_all},
    }
    return res


async def post_prime_gamification_state(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeGamificationState,
):
    user_id: Union[int, float] = raw_data.user_id
    current_xp: Union[int, float] = raw_data.current_xp
    current_level: Union[int, float] = raw_data.current_level
    league_tier: str = raw_data.league_tier
    streak_count: Union[int, float] = raw_data.streak_count
    streak_shields_count: Union[int, float] = raw_data.streak_shields_count
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    achievements_json: str = raw_data.achievements_json
    badges_json: str = raw_data.badges_json
    crown_count: Union[int, float] = raw_data.crown_count
    prime_mode_unlocked_flg: Union[int, float] = raw_data.prime_mode_unlocked_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "current_xp": current_xp,
        "badges_json": badges_json,
        "crown_count": crown_count,
        "league_tier": league_tier,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
        "current_level": current_level,
        "updated_at_dt": updated_at_dt,
        "achievements_json": achievements_json,
        "last_active_date_dt": last_active_date_dt,
        "streak_shields_count": streak_shields_count,
        "prime_mode_unlocked_flg": prime_mode_unlocked_flg,
    }
    new_prime_gamification_state = models.PrimeGamificationState(**record_to_be_added)
    db.add(new_prime_gamification_state)
    db.commit()
    db.refresh(new_prime_gamification_state)
    prime_gamification_state_inserted_record = new_prime_gamification_state.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "prime_gamification_state_inserted_record": prime_gamification_state_inserted_record
        },
    }
    return res


async def put_prime_gamification_state_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeGamificationStateId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_xp: Union[int, float] = raw_data.current_xp
    current_level: Union[int, float] = raw_data.current_level
    league_tier: str = raw_data.league_tier
    streak_count: Union[int, float] = raw_data.streak_count
    streak_shields_count: Union[int, float] = raw_data.streak_shields_count
    last_active_date_dt: str = convert_to_datetime(raw_data.last_active_date_dt)
    achievements_json: str = raw_data.achievements_json
    badges_json: str = raw_data.badges_json
    crown_count: Union[int, float] = raw_data.crown_count
    prime_mode_unlocked_flg: Union[int, float] = raw_data.prime_mode_unlocked_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeGamificationState)
    query = query.filter(and_(models.PrimeGamificationState.id == id))
    prime_gamification_state_edited_record = query.first()

    if prime_gamification_state_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "current_xp": current_xp,
            "badges_json": badges_json,
            "crown_count": crown_count,
            "league_tier": league_tier,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
            "current_level": current_level,
            "updated_at_dt": updated_at_dt,
            "achievements_json": achievements_json,
            "last_active_date_dt": last_active_date_dt,
            "streak_shields_count": streak_shields_count,
            "prime_mode_unlocked_flg": prime_mode_unlocked_flg,
        }.items():
            setattr(prime_gamification_state_edited_record, key, value)

        db.commit()

        db.refresh(prime_gamification_state_edited_record)

        prime_gamification_state_edited_record = (
            prime_gamification_state_edited_record.to_dict()
            if hasattr(prime_gamification_state_edited_record, "to_dict")
            else vars(prime_gamification_state_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "prime_gamification_state_edited_record": prime_gamification_state_edited_record
        },
    }
    return res


async def delete_prime_gamification_state_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeGamificationState)
    query = query.filter(and_(models.PrimeGamificationState.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_gamification_state_deleted = record_to_delete.to_dict()
    else:
        prime_gamification_state_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_gamification_state_deleted": prime_gamification_state_deleted},
    }
    return res


async def put_prime_equipment_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeEquipmentId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    equipment_name: str = raw_data.equipment_name
    is_available_flg: Union[int, float] = raw_data.is_available_flg
    category: str = raw_data.category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeEquipment)
    query = query.filter(and_(models.PrimeEquipment.id == id))
    prime_equipment_edited_record = query.first()

    if prime_equipment_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "category": category,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "equipment_name": equipment_name,
            "is_available_flg": is_available_flg,
        }.items():
            setattr(prime_equipment_edited_record, key, value)

        db.commit()

        db.refresh(prime_equipment_edited_record)

        prime_equipment_edited_record = (
            prime_equipment_edited_record.to_dict()
            if hasattr(prime_equipment_edited_record, "to_dict")
            else vars(prime_equipment_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_equipment_edited_record": prime_equipment_edited_record},
    }
    return res


async def delete_prime_equipment_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeEquipment)
    query = query.filter(and_(models.PrimeEquipment.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_equipment_deleted = record_to_delete.to_dict()
    else:
        prime_equipment_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_equipment_deleted": prime_equipment_deleted},
    }
    return res


async def put_prime_workout_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeWorkoutSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    session_date_dt: str = convert_to_datetime(raw_data.session_date_dt)
    start_time_dt: str = convert_to_datetime(raw_data.start_time_dt)
    end_time_dt: str = convert_to_datetime(raw_data.end_time_dt)
    duration_mins: Union[int, float] = raw_data.duration_mins
    total_xp_earned: Union[int, float] = raw_data.total_xp_earned
    workout_data_json: str = raw_data.workout_data_json
    completed_flg: Union[int, float] = raw_data.completed_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeWorkoutSessions)
    query = query.filter(and_(models.PrimeWorkoutSessions.id == id))
    prime_workout_sessions_edited_record = query.first()

    if prime_workout_sessions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "end_time_dt": end_time_dt,
            "completed_flg": completed_flg,
            "created_at_dt": created_at_dt,
            "duration_mins": duration_mins,
            "start_time_dt": start_time_dt,
            "updated_at_dt": updated_at_dt,
            "session_date_dt": session_date_dt,
            "total_xp_earned": total_xp_earned,
            "workout_data_json": workout_data_json,
        }.items():
            setattr(prime_workout_sessions_edited_record, key, value)

        db.commit()

        db.refresh(prime_workout_sessions_edited_record)

        prime_workout_sessions_edited_record = (
            prime_workout_sessions_edited_record.to_dict()
            if hasattr(prime_workout_sessions_edited_record, "to_dict")
            else vars(prime_workout_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "prime_workout_sessions_edited_record": prime_workout_sessions_edited_record
        },
    }
    return res


async def delete_prime_workout_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeWorkoutSessions)
    query = query.filter(and_(models.PrimeWorkoutSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_workout_sessions_deleted = record_to_delete.to_dict()
    else:
        prime_workout_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_workout_sessions_deleted": prime_workout_sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJiaGFyYW5peHB2dEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIyZTczOWQyY2VkNTA0NWJlYTdkODcwMmJiMjQ0MTc5MSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJCaGFyYW5pZGhhcmFuUyBTIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0NTYyNjY4LCAiZXhwaXJ5X3RpbWUiOiAxNzg0NTYyNjY4fZgP9Q8pwX0JaX_zPHeKUFQxSSKA9wiomm0C4gVu9kqKRVFXBEjwgfrbqHf7si4Heyq5LD2jyv8HVnYCSABkWQs",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_1503f579784e4ddc82e3b22cbd601654",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """n6ZIPdird3w6-cySKa3UKh0cihPKVPhGEUuTr9rOd5s=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def put_prime_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    dob_dt: str = convert_to_datetime(raw_data.dob_dt)
    gender: str = raw_data.gender
    height_cm: Union[int, float] = raw_data.height_cm
    weight_kg: float = raw_data.weight_kg
    goal_type: str = raw_data.goal_type
    workout_location: str = raw_data.workout_location
    estimated_body_fat_pct: float = raw_data.estimated_body_fat_pct
    transformation_plan_json: str = raw_data.transformation_plan_json
    onboarding_completed_flg: Union[int, float] = raw_data.onboarding_completed_flg
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeProfiles)
    query = query.filter(and_(models.PrimeProfiles.id == id))
    prime_profiles_edited_record = query.first()

    if prime_profiles_edited_record:
        for key, value in {
            "id": id,
            "dob_dt": dob_dt,
            "gender": gender,
            "user_id": user_id,
            "goal_type": goal_type,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "workout_location": workout_location,
            "estimated_body_fat_pct": estimated_body_fat_pct,
            "onboarding_completed_flg": onboarding_completed_flg,
            "transformation_plan_json": transformation_plan_json,
        }.items():
            setattr(prime_profiles_edited_record, key, value)

        db.commit()

        db.refresh(prime_profiles_edited_record)

        prime_profiles_edited_record = (
            prime_profiles_edited_record.to_dict()
            if hasattr(prime_profiles_edited_record, "to_dict")
            else vars(prime_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_profiles_edited_record": prime_profiles_edited_record},
    }
    return res


async def delete_prime_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeProfiles)
    query = query.filter(and_(models.PrimeProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_profiles_deleted = record_to_delete.to_dict()
    else:
        prime_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_profiles_deleted": prime_profiles_deleted},
    }
    return res


async def get_prime_missions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeMissions)
    query = query.filter(and_(models.PrimeMissions.id == id))

    prime_missions_one = query.first()

    prime_missions_one = (
        (
            prime_missions_one.to_dict()
            if hasattr(prime_missions_one, "to_dict")
            else vars(prime_missions_one)
        )
        if prime_missions_one
        else prime_missions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_missions_one": prime_missions_one},
    }
    return res


async def post_prime_missions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeMissions,
):
    user_id: Union[int, float] = raw_data.user_id
    mission_type: str = raw_data.mission_type
    title: str = raw_data.title
    description: str = raw_data.description
    target_quantity: Union[int, float] = raw_data.target_quantity
    current_quantity: Union[int, float] = raw_data.current_quantity
    xp_reward: Union[int, float] = raw_data.xp_reward
    badge_reward: str = raw_data.badge_reward
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "user_id": user_id,
        "xp_reward": xp_reward,
        "description": description,
        "end_date_dt": end_date_dt,
        "badge_reward": badge_reward,
        "mission_type": mission_type,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "updated_at_dt": updated_at_dt,
        "target_quantity": target_quantity,
        "current_quantity": current_quantity,
    }
    new_prime_missions = models.PrimeMissions(**record_to_be_added)
    db.add(new_prime_missions)
    db.commit()
    db.refresh(new_prime_missions)
    prime_missions_inserted_record = new_prime_missions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_missions_inserted_record": prime_missions_inserted_record},
    }
    return res


async def put_prime_missions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeMissionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    mission_type: str = raw_data.mission_type
    title: str = raw_data.title
    description: str = raw_data.description
    target_quantity: Union[int, float] = raw_data.target_quantity
    current_quantity: Union[int, float] = raw_data.current_quantity
    xp_reward: Union[int, float] = raw_data.xp_reward
    badge_reward: str = raw_data.badge_reward
    status: str = raw_data.status
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeMissions)
    query = query.filter(and_(models.PrimeMissions.id == id))
    prime_missions_edited_record = query.first()

    if prime_missions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "user_id": user_id,
            "xp_reward": xp_reward,
            "description": description,
            "end_date_dt": end_date_dt,
            "badge_reward": badge_reward,
            "mission_type": mission_type,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "updated_at_dt": updated_at_dt,
            "target_quantity": target_quantity,
            "current_quantity": current_quantity,
        }.items():
            setattr(prime_missions_edited_record, key, value)

        db.commit()

        db.refresh(prime_missions_edited_record)

        prime_missions_edited_record = (
            prime_missions_edited_record.to_dict()
            if hasattr(prime_missions_edited_record, "to_dict")
            else vars(prime_missions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_missions_edited_record": prime_missions_edited_record},
    }
    return res


async def delete_prime_missions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeMissions)
    query = query.filter(and_(models.PrimeMissions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_missions_deleted = record_to_delete.to_dict()
    else:
        prime_missions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_missions_deleted": prime_missions_deleted},
    }
    return res


async def get_prime_daily_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeDailyLogs)
    query = query.filter(and_(models.PrimeDailyLogs.id == id))

    prime_daily_logs_one = query.first()

    prime_daily_logs_one = (
        (
            prime_daily_logs_one.to_dict()
            if hasattr(prime_daily_logs_one, "to_dict")
            else vars(prime_daily_logs_one)
        )
        if prime_daily_logs_one
        else prime_daily_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_daily_logs_one": prime_daily_logs_one},
    }
    return res


async def post_prime_daily_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostPrimeDailyLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    weight_kg: float = raw_data.weight_kg
    protein_g: Union[int, float] = raw_data.protein_g
    water_ml: Union[int, float] = raw_data.water_ml
    sleep_hrs: float = raw_data.sleep_hrs
    measurements_json: str = raw_data.measurements_json
    progress_photo_ref: str = raw_data.progress_photo_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "water_ml": water_ml,
        "protein_g": protein_g,
        "sleep_hrs": sleep_hrs,
        "weight_kg": weight_kg,
        "log_date_dt": log_date_dt,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "measurements_json": measurements_json,
        "progress_photo_ref": progress_photo_ref,
    }
    new_prime_daily_logs = models.PrimeDailyLogs(**record_to_be_added)
    db.add(new_prime_daily_logs)
    db.commit()
    db.refresh(new_prime_daily_logs)
    prime_daily_logs_inserted_record = new_prime_daily_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_daily_logs_inserted_record": prime_daily_logs_inserted_record},
    }
    return res


async def put_prime_daily_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPrimeDailyLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    weight_kg: float = raw_data.weight_kg
    protein_g: Union[int, float] = raw_data.protein_g
    water_ml: Union[int, float] = raw_data.water_ml
    sleep_hrs: float = raw_data.sleep_hrs
    measurements_json: str = raw_data.measurements_json
    progress_photo_ref: str = raw_data.progress_photo_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PrimeDailyLogs)
    query = query.filter(and_(models.PrimeDailyLogs.id == id))
    prime_daily_logs_edited_record = query.first()

    if prime_daily_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "water_ml": water_ml,
            "protein_g": protein_g,
            "sleep_hrs": sleep_hrs,
            "weight_kg": weight_kg,
            "log_date_dt": log_date_dt,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "measurements_json": measurements_json,
            "progress_photo_ref": progress_photo_ref,
        }.items():
            setattr(prime_daily_logs_edited_record, key, value)

        db.commit()

        db.refresh(prime_daily_logs_edited_record)

        prime_daily_logs_edited_record = (
            prime_daily_logs_edited_record.to_dict()
            if hasattr(prime_daily_logs_edited_record, "to_dict")
            else vars(prime_daily_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_daily_logs_edited_record": prime_daily_logs_edited_record},
    }
    return res


async def delete_prime_daily_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PrimeDailyLogs)
    query = query.filter(and_(models.PrimeDailyLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        prime_daily_logs_deleted = record_to_delete.to_dict()
    else:
        prime_daily_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"prime_daily_logs_deleted": prime_daily_logs_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """n6ZIPdird3w6-cySKa3UKh0cihPKVPhGEUuTr9rOd5s="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
