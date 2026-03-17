import json
from unittest.mock import MagicMock, patch

from app.jobs.ingestion import transform, store
from app import models


SAMPLE_RAW = {
    "name": "London",
    "sys": {"country": "GB"},
    "main": {"temp": 15.3, "feels_like": 13.1, "humidity": 72},
    "wind": {"speed": 4.5},
    "weather": [{"description": "light rain"}],
}


def test_transform():
    result = transform(SAMPLE_RAW)
    assert result["city"] == "London"
    assert result["country"] == "GB"
    assert result["temperature_c"] == 15.3
    assert result["humidity_pct"] == 72
    assert result["description"] == "light rain"
    assert json.loads(result["raw_data"])["name"] == "London"


def test_store(db):
    data = transform(SAMPLE_RAW)
    record = store(db, data)
    assert record.id is not None
    assert record.city == "London"


def test_pipeline_run_success():
    mock_raw = SAMPLE_RAW

    with patch("app.jobs.ingestion.settings") as mock_settings, \
         patch("app.jobs.ingestion.SessionLocal") as mock_session_cls, \
         patch("app.jobs.ingestion.httpx.Client") as mock_client_cls:

        mock_settings.city_list = ["London"]
        mock_settings.openweather_api_key = "test-key"

        mock_response = MagicMock()
        mock_response.json.return_value = mock_raw
        mock_client = MagicMock()
        mock_client.get.return_value = mock_response
        mock_client_cls.return_value.__enter__ = MagicMock(return_value=mock_client)
        mock_client_cls.return_value.__exit__ = MagicMock(return_value=False)

        mock_db = MagicMock()
        mock_session_cls.return_value = mock_db

        from app.jobs.ingestion import run_pipeline
        run_pipeline()

        assert mock_db.add.called
        assert mock_db.commit.called
