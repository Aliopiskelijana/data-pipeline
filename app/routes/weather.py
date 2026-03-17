from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.jobs.ingestion import run_pipeline

router = APIRouter(prefix="/weather", tags=["weather"])


@router.get("/latest", response_model=list[schemas.WeatherRecordOut])
def get_latest(db: Session = Depends(get_db)):
    """Latest record for each city."""
    subq = (
        db.query(
            models.WeatherRecord.city,
            func.max(models.WeatherRecord.fetched_at).label("latest"),
        )
        .group_by(models.WeatherRecord.city)
        .subquery()
    )
    records = (
        db.query(models.WeatherRecord)
        .join(subq, (models.WeatherRecord.city == subq.c.city) &
              (models.WeatherRecord.fetched_at == subq.c.latest))
        .all()
    )
    return records


@router.get("/history/{city}", response_model=list[schemas.WeatherRecordOut])
def get_history(city: str, limit: int = 100, db: Session = Depends(get_db)):
    records = (
        db.query(models.WeatherRecord)
        .filter(func.lower(models.WeatherRecord.city) == city.lower())
        .order_by(models.WeatherRecord.fetched_at.desc())
        .limit(limit)
        .all()
    )
    if not records:
        raise HTTPException(status_code=404, detail=f"No data for city: {city}")
    return records


@router.get("/stats", response_model=list[schemas.CityStats])
def get_stats(db: Session = Depends(get_db)):
    rows = (
        db.query(
            models.WeatherRecord.city,
            models.WeatherRecord.country,
            func.avg(models.WeatherRecord.temperature_c).label("avg_temp"),
            func.min(models.WeatherRecord.temperature_c).label("min_temp"),
            func.max(models.WeatherRecord.temperature_c).label("max_temp"),
            func.avg(models.WeatherRecord.humidity_pct).label("avg_humidity"),
            func.count(models.WeatherRecord.id).label("count"),
            func.max(models.WeatherRecord.fetched_at).label("latest"),
        )
        .group_by(models.WeatherRecord.city, models.WeatherRecord.country)
        .all()
    )
    return [
        schemas.CityStats(
            city=r.city,
            country=r.country,
            avg_temperature_c=round(r.avg_temp, 2),
            min_temperature_c=round(r.min_temp, 2),
            max_temperature_c=round(r.max_temp, 2),
            avg_humidity_pct=round(r.avg_humidity, 2),
            record_count=r.count,
            latest_fetch=r.latest,
        )
        for r in rows
    ]


@router.post("/trigger", status_code=202, tags=["pipeline"])
def trigger_pipeline():
    """Manually trigger a pipeline run."""
    import threading
    threading.Thread(target=run_pipeline, daemon=True).start()
    return {"message": "Pipeline triggered"}
