from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True)
    city = Column(String, nullable=False, index=True)
    country = Column(String, nullable=False)
    temperature_c = Column(Float, nullable=False)
    feels_like_c = Column(Float, nullable=False)
    humidity_pct = Column(Integer, nullable=False)
    wind_speed_ms = Column(Float, nullable=False)
    description = Column(String, nullable=False)
    raw_data = Column(Text, nullable=False)  # full JSON for auditability
    fetched_at = Column(DateTime, default=datetime.utcnow, index=True)


class PipelineRun(Base):
    __tablename__ = "pipeline_runs"

    id = Column(Integer, primary_key=True)
    cities_fetched = Column(Integer, nullable=False)
    cities_failed = Column(Integer, nullable=False)
    duration_ms = Column(Integer, nullable=False)
    status = Column(String, nullable=False)  # success | partial | failed
    error_summary = Column(Text, nullable=True)
    ran_at = Column(DateTime, default=datetime.utcnow, index=True)
