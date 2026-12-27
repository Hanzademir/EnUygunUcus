"""UcuzaKaç FastAPI arka ucu: Masaüstü Dashboard + Mini Pop-up Radar + REST API."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ucuzakac import __version__
from ucuzakac.config import PREVIEW_DIR, load_profile, resolve_city_airports, save_profile
from ucuzakac.data.destinations import DISTANCE_LABELS, REGION_LABELS, filter_destinations
from ucuzakac.data.travel_hacks import DEAL_SOURCES, TRAVEL_HACKS
from ucuzakac.database import (
    add_tracked_route,
    delete_tracked_route,
    init_db,
    list_recent_alerts,
    list_tracked_routes,
)
from ucuzakac.services.deals import fetch_live_deals
from ucuzakac.services.flights import search_flights
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.mailer import send_concept_digest_email
from ucuzakac.services.planner import CONCEPTS, generate_random_concept_trip, plan_student_trips
from ucuzakac.services.scheduler import check_tracked_routes_once
from ucuzakac.services.stays_cars import search_stays_and_cars
from ucuzakac.services.tours import compare_tour_vs_diy

STATIC_DIR = Path(__file__).parent / "static"
ASSETS_DIR = Path(__file__).resolve().parents[2] / "assets"

app = FastAPI(title="UcuzaKaç API", version=__version__)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

init_db()


class ProfileUpdate(BaseModel):
    home_city: str | None = None
    country_code: str | None = None
    currency: str | None = None
    max_budget_try: int | None = None
    student_mode: bool | None = None
    digest_schedule: str | None = None
    holiday_lead_days: int | None = None
    smtp_host: str | None = None
    smtp_port: int | None = None
    smtp_user: str | None = None
    smtp_password: str | None = None
    recipient_email: str | None = None


class TrackedRouteCreate(BaseModel):
    origin: str = "IST"
    destination: str
    depart_date: str
    return_date: str | None = None
    target_price_try: float
    max_stops: int = 2
    notes: str = ""


class MailRequest(BaseModel):
    recipient_email: str = ""
    concept_id: str = ""
    use_next_holiday: bool = True
    dry_run: bool = False
    live_flight_lookup: bool = True


@app.get("/", response_class=HTMLResponse)
def dashboard_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/popup", response_class=HTMLResponse)
def popup_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "popup.html")


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "version": __version__}


@app.get("/api/profile")
def api_get_profile() -> dict[str, Any]:
    p = load_profile()
    data = p.model_dump()
    data["smtp_configured"] = bool(p.smtp.user and p.smtp.password)
    if data["smtp"]["password"]:
        data["smtp"]["password"] = "********"
    return data


@app.post("/api/profile")
def api_update_profile(body: ProfileUpdate) -> dict[str, Any]:
    p = load_profile()
    if body.home_city is not None:
        p.home_city = body.home_city
        p.home_airports = resolve_city_airports(body.home_city)
    if body.country_code is not None:
        p.country_code = body.country_code.upper().strip()
    if body.currency is not None:
        p.currency = body.currency.upper().strip()
    if body.max_budget_try is not None:
        p.max_budget_try = body.max_budget_try
    if body.student_mode is not None:
        p.student_mode = body.student_mode
    if body.digest_schedule in ("off", "daily", "weekly", "monthly"):
        p.digest_schedule = body.digest_schedule  # type: ignore[assignment]
    if body.holiday_lead_days is not None:
        p.holiday_lead_days = body.holiday_lead_days
    if body.smtp_host is not None:
        p.smtp.host = body.smtp_host.strip()
    if body.smtp_port is not None:
        p.smtp.port = body.smtp_port
    if body.smtp_user is not None:
        p.smtp.user = body.smtp_user.strip()
    if body.smtp_password is not None and body.smtp_password != "********":
        p.smtp.password = body.smtp_password
    if body.recipient_email is not None:
        p.smtp.recipient_email = body.recipient_email.strip()
    save_profile(p)
    return {"status": "saved", "home_airports": p.home_airports, "country_code": p.country_code}


@app.get("/api/destinations")
def api_destinations(
    region: str = "all",
    distance: str = "all",
    query: str = "",
) -> dict[str, Any]:
    dests = filter_destinations(region=region, distance=distance, query=query)
    return {
        "regions": REGION_LABELS,
        "distances": DISTANCE_LABELS,
        "concepts": CONCEPTS,
        "count": len(dests),
        "destinations": [d.to_dict() for d in dests],
    }


@app.get("/api/flights")
def api_flights(
    destination: str = Query(..., min_length=2),
    origin: str = "",
    depart_date: str = "",
    return_date: str = "",
    currency: str = "",
    max_stops: int | None = None,
) -> dict[str, Any]:
    p = load_profile()
    return search_flights(
        origin=origin or ",".join(p.home_airports),
        destination=destination,
        depart_date=depart_date or None,
        return_date=return_date or None,
        currency=currency or p.currency,
        max_stops=max_stops,
        student_mode=p.student_mode,
    )


@app.get("/api/plan")
def api_plan(
    region: str = "vizesiz",
    distance: str = "all",
    days: int = 5,
    depart_date: str = "",
    max_budget: float | None = None,
    accommodation_tier: str = "hostel",
    include_car: bool = False,
    live: bool = True,
    limit: int = 6,
) -> dict[str, Any]:
    return plan_student_trips(
        region=region,
        distance=distance,
        days=days,
        depart_date=depart_date or None,
        max_budget=max_budget,
        accommodation_tier=accommodation_tier,
        include_car=include_car,
        live_flight_lookup=live,
        limit=limit,
    )


@app.get("/api/random-escape")
def api_random_escape(
    concept_id: str = "",
    use_next_holiday: bool = True,
    live: bool = False,
) -> dict[str, Any]:
    return generate_random_concept_trip(
        concept_id=concept_id or None,
        use_next_holiday=use_next_holiday,
        live_flight_lookup=live,
    )


@app.get("/api/stays-cars")
def api_stays_cars(
    destination: str = "TYO",
    checkin: str = "",
    nights: int = 4,
    adults: int = 1,
    include_car: bool = True,
) -> dict[str, Any]:
    p = load_profile()
    return search_stays_and_cars(
        destination=destination,
        checkin=checkin or None,
        nights=nights,
        adults=adults,
        include_car=include_car,
        currency=p.currency,
    )


@app.get("/api/deals")
def api_deals(query: str = "", region: str = "all", limit: int = 20) -> dict[str, Any]:
    return fetch_live_deals(query=query, region=region, limit=limit)


@app.get("/api/holidays")
def api_holidays(country_code: str = "", months_ahead: int = 8) -> dict[str, Any]:
    p = load_profile()
    cc = country_code.upper().strip() or p.country_code
    return {
        "country_code": cc,
        "holidays": get_upcoming_holidays(cc, months_ahead=months_ahead, lead_days=p.holiday_lead_days),
    }


@app.get("/api/hacks")
def api_hacks() -> dict[str, Any]:
    return {"hacks": TRAVEL_HACKS, "sources": DEAL_SOURCES}


@app.get("/api/tour-vs-diy")
def api_tour_vs_diy(
    destination: str = "TYO",
    days: int | None = None,
    live_rt_flight_try: float | None = None,
    threshold_try: float = 30000.0,
) -> dict[str, Any]:
    return compare_tour_vs_diy(
        destination_code=destination,
        days=days,
        live_rt_flight_try=live_rt_flight_try,
        round_trip_threshold_try=threshold_try,
    )


@app.post("/api/mail/send")
def api_mail_send(body: MailRequest) -> dict[str, Any]:
    res = send_concept_digest_email(
        recipient_email=body.recipient_email or None,
        concept_id=body.concept_id or None,
        use_next_holiday=body.use_next_holiday,
        live_flight_lookup=body.live_flight_lookup,
        dry_run=body.dry_run,
    )
    fname = Path(res["preview_path"]).name
    res["preview_url"] = f"/api/mail/preview/{fname}"
    return res


@app.get("/api/mail/preview/{filename}", response_class=HTMLResponse)
def api_mail_preview(filename: str) -> FileResponse:
    safe_path = (PREVIEW_DIR / Path(filename).name).resolve()
    if not safe_path.exists() or safe_path.parent != PREVIEW_DIR.resolve():
        raise HTTPException(status_code=404, detail="Önizleme bulunamadı")
    return FileResponse(safe_path, media_type="text/html")


@app.get("/api/tracked")
def api_list_tracked() -> dict[str, Any]:
    return {"routes": list_tracked_routes(active_only=True), "alerts": list_recent_alerts(15)}


@app.post("/api/tracked")
def api_add_tracked(body: TrackedRouteCreate) -> dict[str, Any]:
    return add_tracked_route(
        origin=body.origin,
        destination=body.destination,
        depart_date=body.depart_date,
        return_date=body.return_date,
        target_price_try=body.target_price_try,
        max_stops=body.max_stops,
        notes=body.notes,
    )


@app.delete("/api/tracked/{route_id}")
def api_delete_tracked(route_id: int) -> dict[str, Any]:
    return {"deleted": delete_tracked_route(route_id)}


@app.post("/api/tracked/check")
def api_check_tracked() -> dict[str, Any]:
    hits = check_tracked_routes_once(notify=True)
    return {"triggered_count": len(hits), "triggered": hits}
