import json
from datetime import datetime

from app import models


def _insert_record(db, city="London", country="GB", temp=15.0):
    r = models.WeatherRecord(
        city=city,
        country=country,
        temperature_c=temp,
        feels_like_c=temp - 2,
        humidity_pct=70,
        wind_speed_ms=5.0,
        description="clear sky",
        raw_data=json.dumps({"city": city}),
        fetched_at=datetime.utcnow(),
    )
    db.add(r)
    db.commit()
    return r


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_latest_empty(client):
    r = client.get("/weather/latest")
    assert r.status_code == 200
    assert r.json() == []


def test_latest_returns_most_recent(client, db):
    _insert_record(db, "London", temp=10.0)
    _insert_record(db, "London", temp=15.0)
    r = client.get("/weather/latest")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["temperature_c"] == 15.0


def test_history(client, db):
    _insert_record(db, "Tokyo", "JP", 20.0)
    _insert_record(db, "Tokyo", "JP", 22.0)
    r = client.get("/weather/history/Tokyo")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_history_case_insensitive(client, db):
    _insert_record(db, "Berlin", "DE", 8.0)
    r = client.get("/weather/history/berlin")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_history_not_found(client):
    r = client.get("/weather/history/Nowhere")
    assert r.status_code == 404


def test_stats(client, db):
    _insert_record(db, "Sydney", "AU", 25.0)
    _insert_record(db, "Sydney", "AU", 27.0)
    r = client.get("/weather/stats")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 1
    assert data[0]["city"] == "Sydney"
    assert data[0]["record_count"] == 2
    assert data[0]["avg_temperature_c"] == 26.0
