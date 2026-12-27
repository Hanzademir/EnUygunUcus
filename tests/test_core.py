"""UcuzaKaç çekirdek servisler ve API testleri."""

from __future__ import annotations

from fastapi.testclient import TestClient

from ucuzakac.config import resolve_city_airports
from ucuzakac.data.destinations import filter_destinations
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.mailer import send_concept_digest_email
from ucuzakac.services.planner import plan_student_trips
from ucuzakac.services.stays_cars import search_stays_and_cars
from ucuzakac.web.app import app

client = TestClient(app)


def test_city_airport_resolution() -> None:
    assert resolve_city_airports("İstanbul") == ["IST", "SAW"]
    assert resolve_city_airports("Ankara") == ["ESB"]
    assert resolve_city_airports("NRT") == ["NRT"]


def test_visa_free_destinations_filter() -> None:
    balkans = filter_destinations(region="balkanlar")
    assert any(d.code == "BEG" for d in balkans)
    japan_korea = filter_destinations(region="japonya_kore")
    assert any(d.code == "TYO" for d in japan_korea)
    assert any(d.code == "KIX" for d in japan_korea)


def test_holidays_tr_and_global() -> None:
    hols = get_upcoming_holidays("TR", months_ahead=12)
    assert len(hols) > 0
    assert "bridge_tip" in hols[0]


def test_student_trip_planner_offline_fast() -> None:
    res = plan_student_trips(region="balkanlar", days=4, live_flight_lookup=False, limit=3)
    assert res["count"] == 3
    pkgs = res["packages"]
    assert pkgs[0]["totals"]["grand_total_with_food"] <= pkgs[-1]["totals"]["grand_total_with_food"]


def test_stays_and_cars_asia() -> None:
    res = search_stays_and_cars("TYO", nights=5, include_car=True)
    providers = [x["provider"] for x in res["stay_links"]]
    assert any("Agoda" in p for p in providers)
    assert any("Hostelworld" in p for p in providers)


def test_mailer_dry_run_preview() -> None:
    res = send_concept_digest_email(concept_id="japan_korea_hack", live_flight_lookup=False, dry_run=True)
    assert res["sent"] is False
    assert res["preview_path"].endswith(".html")


def test_fastapi_endpoints() -> None:
    assert client.get("/api/health").status_code == 200
    assert client.get("/").status_code == 200
    assert client.get("/popup").status_code == 200
    assert client.get("/api/destinations?region=japonya_kore").status_code == 200
    assert client.get("/api/hacks").status_code == 200
    r_tour = client.get("/api/tour-vs-diy?destination=TYO&live_rt_flight_try=43233")
    assert r_tour.status_code == 200
    assert r_tour.json()["comparison"]["exceeds_student_flight_limit"] is True
