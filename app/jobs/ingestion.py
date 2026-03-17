import json
import logging
import time
from datetime import datetime

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app import models
from app.database import SessionLocal

logger = logging.getLogger(__name__)

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather(city: str, client: httpx.Client) -> dict:
    response = client.get(OPENWEATHER_URL, params={
        "q": city,
        "appid": settings.openweather_api_key,
        "units": "metric",
    })
    response.raise_for_status()
    return response.json()


def transform(raw: dict) -> dict:
    return {
        "city": raw["name"],
        "country": raw["sys"]["country"],
        "temperature_c": raw["main"]["temp"],
        "feels_like_c": raw["main"]["feels_like"],
        "humidity_pct": raw["main"]["humidity"],
        "wind_speed_ms": raw["wind"]["speed"],
        "description": raw["weather"][0]["description"],
        "raw_data": json.dumps(raw),
    }


def store(db: Session, record_data: dict) -> models.WeatherRecord:
    record = models.WeatherRecord(**record_data)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def run_pipeline() -> None:
    start = time.monotonic()
    cities = settings.city_list
    fetched, failed = 0, 0
    errors: list[str] = []

    db: Session = SessionLocal()
    try:
        with httpx.Client(timeout=10.0) as client:
            for city in cities:
                try:
                    raw = fetch_weather(city, client)
                    record_data = transform(raw)
                    store(db, record_data)
                    fetched += 1
                    logger.info("Fetched weather for %s (%.1f°C)", city, record_data["temperature_c"])
                except Exception as e:
                    failed += 1
                    errors.append(f"{city}: {e}")
                    logger.warning("Failed to fetch %s: %s", city, e)

        duration_ms = int((time.monotonic() - start) * 1000)
        status = "success" if failed == 0 else ("failed" if fetched == 0 else "partial")
        run_log = models.PipelineRun(
            cities_fetched=fetched,
            cities_failed=failed,
            duration_ms=duration_ms,
            status=status,
            error_summary="; ".join(errors) if errors else None,
        )
        db.add(run_log)
        db.commit()
        logger.info("Pipeline done: %d fetched, %d failed in %dms", fetched, failed, duration_ms)

    except Exception as e:
        logger.error("Pipeline crashed: %s", e)
    finally:
        db.close()
