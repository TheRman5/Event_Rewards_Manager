from datetime import datetime, timezone, timedelta
import pytest
from pydantic import ValidationError
from app.schemas import EventCreate


def payload():
    now = datetime(2027, 1, 5, tzinfo=timezone.utc)
    return dict(name="Campus Basketball", venue_name="University Arena", start_time=now,
                end_time=now+timedelta(hours=2), polygon=[[-84,35],[-83.99,35],[-83.99,35.01],[-84,35]])


def test_valid_event():
    assert EventCreate(**payload()).random_check_count == 6


def test_unclosed_polygon_rejected():
    with pytest.raises(ValidationError):
        EventCreate(**{**payload(), "polygon": [[-84,35],[-83.99,35],[-83.99,35.01]]})


def test_naive_datetimes_rejected():
    p = payload()
    p["start_time"] = p["start_time"].replace(tzinfo=None)
    with pytest.raises(ValidationError):
        EventCreate(**p)
