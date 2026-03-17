# Cloud Data Pipeline

Automated weather data ingestion, processing, storage, and serving with scheduled jobs.

## How It Works

```
Scheduler (every 30min)
        ↓
  Ingest: OpenWeather API → fetch per city
        ↓
  Transform: normalize units, extract fields
        ↓
  Store: PostgreSQL
        ↓
  Serve: FastAPI endpoints
        ↓
  Log: PipelineRun record (success/partial/failed)
```

## Features

- Scheduled data ingestion (configurable interval)
- Multi-city support
- Historical data storage
- Per-city statistics (avg/min/max temperature, humidity)
- Pipeline run history with error tracking
- Manual trigger endpoint
- Docker support

## Tech Stack

| Layer     | Tech                        |
|-----------|-----------------------------|
| API       | FastAPI                     |
| Scheduler | APScheduler                 |
| HTTP      | httpx                       |
| DB        | PostgreSQL (Neon free tier) |
| Deploy    | Render / Docker             |
| Data      | OpenWeatherMap API (free)   |

## Quick Start (Docker)

```bash
cp .env.example .env
# Add your OpenWeather API key to .env

docker-compose up --build
```

API: http://localhost:8000/docs

## Quick Start (local)

```bash
pip install -r requirements.txt
cp .env.example .env
# Add OPENWEATHER_API_KEY to .env

uvicorn app.main:app --reload
```

## Get a Free API Key

1. Sign up at https://openweathermap.org/api
2. Go to API Keys → copy your key
3. Add to `.env`: `OPENWEATHER_API_KEY=your_key`

## API Reference

### Weather Data
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | /weather/latest           | Latest record per city   |
| GET    | /weather/history/{city}   | Historical records       |
| GET    | /weather/stats            | Aggregated city stats    |
| POST   | /weather/trigger          | Manually run pipeline    |

### Pipeline Monitoring
| Method | Endpoint         | Description        |
|--------|------------------|--------------------|
| GET    | /pipeline/runs   | Pipeline run history|

## Example Response

```json
// GET /weather/latest
[
  {
    "city": "London",
    "country": "GB",
    "temperature_c": 12.4,
    "feels_like_c": 10.1,
    "humidity_pct": 78,
    "wind_speed_ms": 5.1,
    "description": "overcast clouds",
    "fetched_at": "2024-01-15T14:30:00"
  }
]
```

## Deploy to Render (free)

1. Push to GitHub
2. Render → New → Blueprint → connect repo
3. Set `OPENWEATHER_API_KEY` in Render dashboard

## Configuration

| Variable                | Default                      | Description              |
|-------------------------|------------------------------|--------------------------|
| `OPENWEATHER_API_KEY`   | required                     | OpenWeather API key      |
| `FETCH_INTERVAL_MINUTES`| 30                           | How often to fetch data  |
| `CITIES`                | London,Tokyo,New York,...    | Comma-separated city list|

## Run Tests

```bash
pytest tests/ -v
```
