"""
Tests for the USGS ingestion module.

Live network calls are mocked (this sandbox's egress policy blocks
earthquake.usgs.gov anyway - see app/ingestion/usgs.py docstring), but the
mocked payload is shaped identically to the real GeoJSON feed, so these
tests exercise the exact same validation / normalization / dedup code path
that runs against the live API in production.
"""
from unittest.mock import MagicMock, patch

from app.ingestion.usgs import _validate_and_normalize, ingest_usgs_earthquakes
from app.models.earthquake import Earthquake
from app.models.system import DataSourceStatus


def _feature(event_id="us1", mag=5.0, lat=13.08, lon=80.27, time_ms=1754700000000, **extra):
    props = {"mag": mag, "place": "test place", "time": time_ms, "tsunami": 0, "type": "earthquake"}
    props.update(extra)
    return {"id": event_id, "properties": props, "geometry": {"type": "Point", "coordinates": [lon, lat, 10.0]}}


class TestValidation:
    def test_valid_feature_normalizes_correctly(self):
        record = _validate_and_normalize(_feature())
        assert record is not None
        assert record["magnitude"] == 5.0
        assert record["latitude"] == 13.08

    def test_rejects_latitude_out_of_range(self):
        assert _validate_and_normalize(_feature(lat=199.0)) is None

    def test_rejects_longitude_out_of_range(self):
        assert _validate_and_normalize(_feature(lon=999.0)) is None

    def test_rejects_missing_timestamp(self):
        bad = _feature()
        bad["properties"]["time"] = None
        assert _validate_and_normalize(bad) is None

    def test_missing_magnitude_is_nullable_not_rejected(self):
        """Spec: never fabricate missing fields - store NULL, don't drop the whole record."""
        bad = _feature()
        bad["properties"]["mag"] = None
        record = _validate_and_normalize(bad)
        assert record is not None
        assert record["magnitude"] is None

    def test_rejects_missing_coordinates(self):
        bad = _feature()
        bad["geometry"]["coordinates"] = []
        assert _validate_and_normalize(bad) is None


class TestIngestionPipeline:
    def test_valid_records_are_inserted(self, db_session):
        payload = {"features": [_feature("us1"), _feature("us2", lat=-8.1, lon=72.5)]}
        mock_resp = MagicMock(json=MagicMock(return_value=payload))
        mock_resp.raise_for_status.return_value = None
        with patch("httpx.Client") as MockClient:
            MockClient.return_value.__enter__.return_value.get.return_value = mock_resp
            stats = ingest_usgs_earthquakes(db_session, window="day")

        assert stats["records_inserted"] == 2
        assert stats["duplicates"] == 0
        assert db_session.query(Earthquake).count() == 2

    def test_duplicate_events_are_not_reinserted(self, db_session):
        payload = {"features": [_feature("us1")]}
        mock_resp = MagicMock(json=MagicMock(return_value=payload))
        mock_resp.raise_for_status.return_value = None
        with patch("httpx.Client") as MockClient:
            MockClient.return_value.__enter__.return_value.get.return_value = mock_resp
            ingest_usgs_earthquakes(db_session, window="day")
            stats2 = ingest_usgs_earthquakes(db_session, window="day")

        assert stats2["records_inserted"] == 0
        assert stats2["duplicates"] == 1
        assert db_session.query(Earthquake).count() == 1

    def test_malformed_records_are_rejected_not_crashed(self, db_session):
        payload = {"features": [_feature("us1"), _feature("us_bad", lat=999.0)]}
        mock_resp = MagicMock(json=MagicMock(return_value=payload))
        mock_resp.raise_for_status.return_value = None
        with patch("httpx.Client") as MockClient:
            MockClient.return_value.__enter__.return_value.get.return_value = mock_resp
            stats = ingest_usgs_earthquakes(db_session, window="day")

        assert stats["records_inserted"] == 1
        assert stats["rejected"] == 1

    def test_api_failure_does_not_crash_and_marks_offline(self, db_session):
        with patch("httpx.Client") as MockClient:
            MockClient.return_value.__enter__.return_value.get.side_effect = Exception("network down")
            stats = ingest_usgs_earthquakes(db_session, window="day")

        assert stats["status"] == "failure"
        assert stats["records_inserted"] == 0
        status_row = db_session.query(DataSourceStatus).filter_by(source="USGS").one()
        assert status_row.status == "OFFLINE"
        assert status_row.last_error is not None

    def test_disabled_source_skips_network_call(self, db_session):
        from app.core.config import get_settings
        settings = get_settings()
        original = settings.USGS_ENABLED
        settings.USGS_ENABLED = False
        try:
            with patch("httpx.Client") as MockClient:
                stats = ingest_usgs_earthquakes(db_session, window="day")
                MockClient.assert_not_called()
            assert stats["status"] == "disabled"
        finally:
            settings.USGS_ENABLED = original
