from datetime import datetime, timezone
from uuid import UUID
from pydantic import BaseModel, Field, field_validator, model_validator


class EventCreate(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    description: str = Field(default="", max_length=3000)
    venue_name: str = Field(min_length=2, max_length=200)
    address: str = Field(default="", max_length=300)
    start_time: datetime
    end_time: datetime
    random_check_count: int = Field(default=6, ge=0, le=30)
    retry_window_seconds: int = Field(default=60, ge=10, le=180)
    polygon: list[list[float]] = Field(min_length=4, max_length=1000)

    @field_validator("polygon")
    @classmethod
    def valid_polygon(cls, polygon):
        if polygon[0] != polygon[-1]:
            raise ValueError("polygon ring must be closed")
        if len(set(map(tuple, polygon[:-1]))) < 3:
            raise ValueError("polygon needs three distinct vertices")
        for p in polygon:
            if len(p) != 2 or not (-180 <= p[0] <= 180) or not (-90 <= p[1] <= 90):
                raise ValueError("polygon coordinates must be [longitude, latitude]")
        return polygon

    @model_validator(mode="after")
    def valid_times(self):
        if self.start_time.tzinfo is None or self.end_time.tzinfo is None:
            raise ValueError("event times must have timezone offsets")
        if (self.end_time - self.start_time).total_seconds() < 900:
            raise ValueError("event duration must be at least 15 minutes")
        return self


class LocationSampleIn(BaseModel):
    event_id: UUID
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    accuracy_meters: float = Field(gt=0, le=10000)
    captured_at: datetime

    @field_validator("captured_at")
    @classmethod
    def timezone_required(cls, value):
        if value.tzinfo is None:
            raise ValueError("captured_at must include timezone")
        return value
