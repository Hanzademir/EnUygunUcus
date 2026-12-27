"""Öğrenci bütçesi dostu tam paket (Uçak + Hostel/Otel + Günlük Masraf + Araç) & rastgele konsept rota planlayıcı."""

from __future__ import annotations

import random
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta
from typing import Any

from ucuzakac.config import load_profile
from ucuzakac.data.destinations import (
    DESTINATIONS,
    Destination,
    filter_destinations,
)
from ucuzakac.services.currency import eur_to, format_money
from ucuzakac.services.flights import build_flight_booking_links, search_flights
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.stays_cars import build_car_rental_links, build_stay_links


def _build_package_for_dest(
    dest: Destination,
    origin: str,
    depart_date: str,
    return_date: str,
    days: int,
    currency: str,
    accommodation_tier: str,
    include_car: bool,
    live_flight_lookup: bool,
) -> dict[str, Any]:
    nights = max(1, days - 1)
    flight_price: float
    flight_is_live = False
    flight_summary = f"Tahmini kampanyalı ({', '.join(dest.cheap_airlines[:2])})"
    flight_stops = 1 if dest.distance_band == "uzak" else 0
    origin_used = origin.split(",")[0].strip().upper()

    if live_flight_lookup:
        try:
            res = search_flights(
                origin=origin,
                destination=dest.code,
                depart_date=depart_date,
                return_date=return_date,
                currency=currency,
                student_mode=True,
                record_history=True,
            )
            if res.get("cheapest"):
                ch = res["cheapest"]
                flight_price = float(ch["price"])
                flight_is_live = True
                flight_summary = f"{ch['airline_str']} • {ch['stops_label']} ({ch['duration_str']})"
                flight_stops = int(ch["stops"])
                origin_used = ch["origin"]
            else:
                flight_price = eur_to(dest.typical_rt_flight_eur, currency)
        except Exception:
            flight_price = eur_to(dest.typical_rt_flight_eur, currency)
    else:
        flight_price = eur_to(dest.typical_rt_flight_eur, currency)

    night_eur = dest.hostel_eur_per_night if accommodation_tier == "hostel" else dest.budget_hotel_eur_per_night
    stay_total = eur_to(night_eur * nights, currency)
    food_transit_total = eur_to(dest.daily_food_transit_eur * days, currency)
    car_total = eur_to(dest.car_rental_eur_per_day * days, currency) if (include_car and dest.car_rental_eur_per_day > 0) else 0.0

    core_total = round(flight_price + stay_total + car_total, 2)
    grand_total = round(core_total + food_transit_total, 2)

    is_turkey = dest.country_code == "TR"
    is_asia = dest.region in ("asya", "japonya_kore", "orta_asya")

    return {
        "code": dest.code,
        "city": dest.city,
        "country": dest.country,
        "region": dest.region,
        "distance_band": dest.distance_band,
        "flight_hours": dest.flight_hours_from_ist,
        "visa_status": dest.visa_status_tr,
        "visa_note": dest.visa_note,
        "depart_date": depart_date,
        "return_date": return_date,
        "days": days,
        "nights": nights,
        "currency": currency,
        "flight": {
            "origin": origin_used,
            "destination": dest.code,
            "price": flight_price,
            "price_fmt": format_money(flight_price, currency),
            "is_live": flight_is_live,
            "summary": flight_summary,
            "stops": flight_stops,
            "cheap_airlines": list(dest.cheap_airlines),
            "self_transfer_hubs": list(dest.self_transfer_hubs),
        },
        "accommodation": {
            "tier": "Hostel / Pansiyon" if accommodation_tier == "hostel" else "Ekonomik Otel",
            "per_night_fmt": format_money(eur_to(night_eur, currency), currency),
            "total": stay_total,
            "total_fmt": format_money(stay_total, currency),
        },
        "daily_expenses": {
            "per_day_fmt": format_money(eur_to(dest.daily_food_transit_eur, currency), currency),
            "total": food_transit_total,
            "total_fmt": format_money(food_transit_total, currency),
        },
        "car_rental": {
            "included": include_car and dest.car_rental_eur_per_day > 0,
            "total": car_total,
            "total_fmt": format_money(car_total, currency),
        },
        "totals": {
            "flight_plus_stay": core_total,
            "flight_plus_stay_fmt": format_money(core_total, currency),
            "grand_total_with_food": grand_total,
            "grand_total_fmt": format_money(grand_total, currency),
            "per_day_avg_fmt": format_money(grand_total / max(1, days), currency),
        },
        "student_tip": dest.student_tip,
        "vibe_tags": list(dest.vibe_tags),
        "links": {
            "flights": build_flight_booking_links(origin_used, dest.code, depart_date, return_date)[:4],
            "stays": build_stay_links(dest.city, depart_date, return_date, 1, is_turkey, is_asia)[:3],
            "cars": build_car_rental_links(dest.city, depart_date, return_date, is_turkey)[:2],
        },
    }


def plan_student_trips(
    origin: str | None = None,
    region: str = "vizesiz",
    distance: str = "all",
    days: int = 5,
    depart_date: str | None = None,
    max_budget: float | None = None,
    currency: str | None = None,
    accommodation_tier: str = "hostel",
    include_car: bool = False,
    live_flight_lookup: bool = True,
    limit: int = 6,
) -> dict[str, Any]:
    """
    Belirtilen bölge/mesafe/gün/bütçe için Uçak + Hostel/Otel + Günlük Masraf paketlerini hesaplar ve en ucuzdan sıralar.
    """
    profile = load_profile()
    orig = origin or ",".join(profile.home_airports)
    curr = (currency or profile.currency).upper()
    dep = depart_date or (date.today() + timedelta(days=45)).isoformat()
    dep_dt = date.fromisoformat(dep)
    ret_dt = dep_dt + timedelta(days=max(2, days))
    ret = ret_dt.isoformat()

    candidates = filter_destinations(region=region, distance=distance, visa_free_only=(region != "yurtici" and region != "all"))
    if not candidates:
        candidates = list(DESTINATIONS)

    # Canlı sorguyu hızlı tutmak için önce tahmini toplam maliyete göre en iyi adayları seç
    candidates.sort(key=lambda d: d.typical_rt_flight_eur + d.hostel_eur_per_night * max(1, days - 1))
    shortlist = candidates[: max(limit, 6) if live_flight_lookup else len(candidates)]

    packages: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [
            pool.submit(
                _build_package_for_dest,
                d,
                orig,
                dep,
                ret,
                days,
                curr,
                accommodation_tier,
                include_car,
                live_flight_lookup,
            )
            for d in shortlist
        ]
        for fut in as_completed(futs):
            packages.append(fut.result())

    if max_budget is not None and max_budget > 0:
        within = [p for p in packages if p["totals"]["grand_total_with_food"] <= max_budget]
        if within:
            packages = within

    packages.sort(key=lambda p: p["totals"]["grand_total_with_food"])

    return {
        "origin": orig,
        "region": region,
        "distance": distance,
        "depart_date": dep,
        "return_date": ret,
        "days": days,
        "currency": curr,
        "accommodation_tier": accommodation_tier,
        "live_flight_lookup": live_flight_lookup,
        "count": min(len(packages), limit),
        "packages": packages[:limit],
    }


CONCEPTS: list[dict[str, Any]] = [
    {
        "id": "balkan_weekend",
        "title": "🏔️ Vizesiz Balkanlar Öğrenci Kaçamağı",
        "subtitle": "Pasaportunu kap, vize beklemeden 4 günde Avrupa havası al!",
        "region": "balkanlar",
        "days": 4,
    },
    {
        "id": "japan_korea_hack",
        "title": "🇯🇵 Aktarmalı Japonya & Kore Öğrenci Rüyası",
        "subtitle": "Çin/Körfez aktarma hackleri ve kapsül otellerle vizesiz Uzak Doğu!",
        "region": "japonya_kore",
        "days": 8,
    },
    {
        "id": "asia_backpacker",
        "title": "🌴 Güneydoğu Asya Sırt Çantalı Cenneti",
        "subtitle": "Gecesi 10€ havuzlu hosteller ve 2€ sokak lezzetleriyle vizesiz tropik kaçış!",
        "region": "asya",
        "days": 8,
    },
    {
        "id": "id_card_caucasus",
        "title": "🪪 Pasaportsüz! Sadece Kimlikle Yurt Dışı",
        "subtitle": "Gürcistan ve Azerbaycan'a yeni TC kimliğinle hafta sonu kaçamağı!",
        "region": "kafkasya",
        "days": 4,
    },
    {
        "id": "turkey_escape",
        "title": "🇹🇷 Türkiye İçi Süper Ekonomik Hafta Sonu",
        "subtitle": "Pansiyon + ucuz iç hat biletiyle bütçeyi yormayan yurt içi rotalar!",
        "region": "yurtici",
        "days": 3,
    },
]


def generate_random_concept_trip(
    concept_id: str | None = None,
    origin: str | None = None,
    use_next_holiday: bool = True,
    live_flight_lookup: bool = True,
) -> dict[str, Any]:
    """Konseptli (veya rastgele seçilmiş) bir seyahat paketi üretir; istenirse yaklaşan resmi tatile hizalar."""
    profile = load_profile()
    concept = next((c for c in CONCEPTS if c["id"] == concept_id), None) or random.choice(CONCEPTS)

    holiday_used = None
    depart_date = (date.today() + timedelta(days=45)).isoformat()
    days = concept["days"]

    if use_next_holiday:
        holidays = get_upcoming_holidays(profile.country_code, months_ahead=6, lead_days=profile.holiday_lead_days)
        # 20 günden daha ilerideki ilk tatili seç ki biletler ucuz olsun
        ideal = next((h for h in holidays if h["days_until"] >= 20), holidays[0] if holidays else None)
        if ideal:
            holiday_used = ideal
            depart_date = ideal["suggested_depart"]
            if concept["region"] in ("balkanlar", "kafkasya", "yurtici"):
                days = max(3, ideal["suggested_days"])

    plan = plan_student_trips(
        origin=origin or ",".join(profile.home_airports),
        region=concept["region"],
        days=days,
        depart_date=depart_date,
        currency=profile.currency,
        accommodation_tier="hostel",
        live_flight_lookup=live_flight_lookup,
        limit=4,
    )

    return {
        "concept": concept,
        "holiday_aligned": holiday_used,
        "plan": plan,
    }
