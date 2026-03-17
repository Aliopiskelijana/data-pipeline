from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class WeatherRecordOut(BaseModel):
    id: int
    city: str
    country: str
    temperature_c: float
    feels_like_c: float
    humidity_pct: int
    wind_speed_ms: float
    description: str
    fetched_at: datetime

    class Config:
        from_attributes = True


class CityStats(BaseModel):
    city: str
    country: str
    avg_temperature_c: float
    min_temperature_c: float
    max_temperature_c: float
    avg_humidity_pct: float
    record_count: int
    latest_fetch: datetime


class PipelineRunOut(BaseModel):
    id: int
    cities_fetched: int
    cities_failed: int
    duration_ms: int
    status: str
    error_summary: Optional[str]
    ran_at: datetime

    class Config:
        from_attributes = True
