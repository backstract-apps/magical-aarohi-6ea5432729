from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class PrimeDailyLogs(Base):
    __tablename__ = "prime_daily_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    log_date_dt = Column(DateTime, server_default=text_sql("now()"))
    weight_kg = Column(Float, nullable=True)
    protein_g = Column(Integer, nullable=True)
    water_ml = Column(Integer, nullable=True)
    sleep_hrs = Column(Float, nullable=True)
    measurements_json = Column(String, nullable=True)
    progress_photo_ref = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrimeEquipment(Base):
    __tablename__ = "prime_equipment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    equipment_name = Column(String)
    is_available_flg = Column(Integer, nullable=True)
    category = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrimeGamificationState(Base):
    __tablename__ = "prime_gamification_state"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    current_xp = Column(Integer, nullable=True)
    current_level = Column(Integer, nullable=True)
    league_tier = Column(String, nullable=True)
    streak_count = Column(Integer, nullable=True)
    streak_shields_count = Column(Integer, nullable=True)
    last_active_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    achievements_json = Column(String, nullable=True)
    badges_json = Column(String, nullable=True)
    crown_count = Column(Integer, nullable=True)
    prime_mode_unlocked_flg = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrimeMissions(Base):
    __tablename__ = "prime_missions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    mission_type = Column(String)
    title = Column(String)
    description = Column(String, nullable=True)
    target_quantity = Column(Integer, nullable=True)
    current_quantity = Column(Integer, nullable=True)
    xp_reward = Column(Integer, nullable=True)
    badge_reward = Column(String, nullable=True)
    status = Column(String, nullable=True)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrimeProfiles(Base):
    __tablename__ = "prime_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    dob_dt = Column(DateTime, server_default=text_sql("now()"))
    gender = Column(String)
    height_cm = Column(Integer, nullable=True)
    weight_kg = Column(Float, nullable=True)
    goal_type = Column(String)
    workout_location = Column(String, nullable=True)
    estimated_body_fat_pct = Column(Float, nullable=True)
    transformation_plan_json = Column(String, nullable=True)
    onboarding_completed_flg = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PrimeWorkoutSessions(Base):
    __tablename__ = "prime_workout_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    session_date_dt = Column(DateTime, server_default=text_sql("now()"))
    start_time_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_time_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    duration_mins = Column(Integer, nullable=True)
    total_xp_earned = Column(Integer, nullable=True)
    workout_data_json = Column(String, nullable=True)
    completed_flg = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


