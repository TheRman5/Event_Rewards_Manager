import json
from datetime import datetime, timezone, timedelta
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from .auth import current_user, admin_user
from .config import get_settings
from .database import get_db
from .schedule import generate_check_offsets
from .schemas import EventCreate, LocationSampleIn

app = FastAPI(title="Event Tracking API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in get_settings().cors_origins.split(",") if x.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "healthy", "application": "Event Tracking"}


@app.get("/api/v1/events")
def events(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT id, name, description, venue_name, address, start_time, end_time, status,
               extensions.ST_AsGeoJSON(geofence)::json AS geofence
        FROM public.events WHERE organization_id=:org
          AND status IN ('published','active') AND end_time > now()
        ORDER BY start_time LIMIT 100
    """), {"org": user["organization_id"]}).mappings().all()
    return [dict(row) for row in rows]


@app.get("/api/v1/points/balance")
def balance(user=Depends(current_user), db: Session = Depends(get_db)):
    val = db.execute(text("""
        SELECT COALESCE(SUM(amount),0) FROM public.point_transactions WHERE user_id=:uid
    """), {"uid": user["id"]}).scalar_one()
    return {"balance": int(val)}


@app.post("/api/v1/attendance/location")
def report_location(sample: LocationSampleIn, user=Depends(current_user), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    if sample.captured_at > now + timedelta(seconds=15) or sample.captured_at < now - timedelta(minutes=5):
        raise HTTPException(status_code=422, detail="Location sample timestamp is outside allowable interval")
    try:
        result = db.execute(text("""
            WITH allowed AS (
                SELECT s.id AS session_id, e.geofence
                FROM public.attendance_sessions s
                JOIN public.events e ON e.id=s.event_id
                WHERE s.user_id=:uid AND s.event_id=:eid AND e.organization_id=:org
                  AND s.status='pending' AND e.status='active'
                  AND now() BETWEEN e.start_time AND e.end_time
            ), inserted AS (
                INSERT INTO public.location_samples
                    (attendance_session_id, location, accuracy_meters, captured_at)
                SELECT allowed.session_id,
                       extensions.ST_SetSRID(extensions.ST_MakePoint(:lon, :lat),4326)::extensions.geography,
                       :accuracy, :captured
                FROM allowed RETURNING id
            )
            SELECT (SELECT id FROM inserted) AS sample_id,
                   (SELECT extensions.ST_Covers(geofence, extensions.ST_SetSRID(extensions.ST_MakePoint(:lon, :lat),4326)) FROM allowed) AS inside_polygon
        """), {"uid": user["id"], "eid": sample.event_id, "org": user["organization_id"],
                 "lat": sample.latitude, "lon": sample.longitude, "accuracy": sample.accuracy_meters,
                 "captured": sample.captured_at}).mappings().one()
    except Exception:
        db.rollback()
        raise
    if result["sample_id"] is None:
        db.rollback()
        raise HTTPException(status_code=409, detail="No active attendance session for this event")
    db.commit()
    return {"stored": True, "inside_polygon": result["inside_polygon"],
            "sufficient_accuracy": sample.accuracy_meters <= 30,
            "verification_status": "pending_worker_integration"}


@app.get("/api/v1/admin/events")
def admin_events(admin=Depends(admin_user), db: Session = Depends(get_db)):
    rows = db.execute(text("""
        SELECT id, name, venue_name, start_time, end_time, status FROM public.events
        WHERE organization_id=:org ORDER BY start_time DESC LIMIT 100
    """), {"org": admin["organization_id"]}).mappings().all()
    return [dict(row) for row in rows]


@app.post("/api/v1/admin/events", status_code=201)
def create_event(data: EventCreate, admin=Depends(admin_user), db: Session = Depends(get_db)):
    duration = int((data.end_time - data.start_time).total_seconds())
    try:
        generate_check_offsets(duration, data.random_check_count)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    geojson = json.dumps({"type": "Polygon", "coordinates": [data.polygon]})
    try:
        # ST_IsValid, nonzero area, and WGS84 data are enforced in SQL.
        row = db.execute(text("""
            INSERT INTO public.events (
                organization_id, created_by, name, description, venue_name, address,
                geofence, start_time, end_time, random_check_count, retry_window_seconds
            ) VALUES (
                :org, :uid, :name, :description, :venue_name, :address,
                extensions.ST_SetSRID(extensions.ST_GeomFromGeoJSON(:polygon),4326), :start_time, :end_time,
                :random_check_count, :retry_window_seconds
            ) RETURNING id, name, status
        """), {"org": admin["organization_id"], "uid": admin["id"],
                    **data.model_dump(exclude={"polygon"}), "polygon": geojson}).mappings().one()
    except Exception:
        db.rollback()
        raise
    db.commit()
    return dict(row)
