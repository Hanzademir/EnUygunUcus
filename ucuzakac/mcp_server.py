"""UcuzaKaç MCP Sunucusu — Antigravity, Claude Desktop, Cursor ve VS Code için tam teşekküllü ucuz seyahat MCP'si."""

from __future__ import annotations

import json
from typing import Any

try:
    from mcp.server.mcpserver import MCPServer as _MCPServer
except ImportError:  # mcp 1.x fallback
    from mcp.server.fastmcp import FastMCP as _MCPServer  # type: ignore[no-redef]

from ucuzakac.config import load_profile, resolve_city_airports, save_profile
from ucuzakac.data.destinations import DISTANCE_LABELS, REGION_LABELS, filter_destinations
from ucuzakac.data.travel_hacks import DEAL_SOURCES, TRAVEL_HACKS
from ucuzakac.database import add_tracked_route, delete_tracked_route, get_price_history, list_tracked_routes
from ucuzakac.services.deals import fetch_live_deals
from ucuzakac.services.flights import search_flights
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.mailer import send_concept_digest_email
from ucuzakac.services.planner import CONCEPTS, generate_random_concept_trip, plan_student_trips
from ucuzakac.services.scheduler import check_tracked_routes_once
from ucuzakac.services.stays_cars import search_stays_and_cars
from ucuzakac.services.tours import compare_tour_vs_diy

mcp = _MCPServer(
    name="ucuzakac",
    instructions=(
        "UcuzaKaç, Türkiye tabanlı (ancak kullanıcının ülkesine göre özelleştirilebilen) "
        "öğrenci bütçesi dostu ucuz uçuş, hostel/pansiyon/otel, araç kiralama, vizesiz rota planlayıcı "
        "ve kampanya radarıdır. Kullanıcı uzaklık/bölge belirtmediyse önce sormayı öner "
        "(ör. Yurt İçi, Balkanlar, Kafkasya, Japonya/Asya) ve öğrenci bütçesi için aktarmalı daha ucuz uçuşları öne çıkar."
    ),
)


def _dump(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.tool()
def get_user_profile() -> str:
    """Kullanıcının kayıtlı lokasyon, kalkış havalimanı, ülke takvimi, para birimi ve bütçe profilini döndürür."""
    p = load_profile()
    data = p.model_dump()
    if data.get("smtp", {}).get("password"):
        data["smtp"]["password"] = "********"
    return _dump(data)


@mcp.tool()
def configure_user_profile(
    home_city: str | None = None,
    country_code: str | None = None,
    currency: str | None = None,
    max_budget_try: int | None = None,
    student_mode: bool | None = None,
    recipient_email: str | None = None,
    digest_schedule: str | None = None,
    holiday_lead_days: int | None = None,
) -> str:
    """
    Kullanıcının lokasyonunu, tatil takvimi ülkesini (ör. TR, DE, GB), bütçesini ve bülten e-posta ayarlarını günceller.
    home_city örneği: 'Istanbul', 'Ankara', 'Izmir' veya doğrudan 'IST,SAW'.
    """
    p = load_profile()
    if home_city:
        p.home_city = home_city
        p.home_airports = resolve_city_airports(home_city)
    if country_code:
        p.country_code = country_code.upper().strip()
    if currency:
        p.currency = currency.upper().strip()
    if max_budget_try is not None:
        p.max_budget_try = max_budget_try
    if student_mode is not None:
        p.student_mode = student_mode
    if recipient_email is not None:
        p.smtp.recipient_email = recipient_email.strip()
    if digest_schedule in ("off", "daily", "weekly", "monthly"):
        p.digest_schedule = digest_schedule  # type: ignore[assignment]
    if holiday_lead_days is not None:
        p.holiday_lead_days = max(7, min(180, holiday_lead_days))
    save_profile(p)
    return _dump({"status": "updated", "home_city": p.home_city, "home_airports": p.home_airports, "country_code": p.country_code, "currency": p.currency})


@mcp.tool()
def list_visa_free_destinations(
    region: str = "vizesiz",
    distance: str = "all",
    query: str = "",
) -> str:
    """
    Türkiye (Bordo pasaport) için 2026 güncel vizesiz yurt dışı ve yurt içi destinasyonları listeler.
    region: all | vizesiz | yurtici | balkanlar | kafkasya | ortadogu | orta_asya | japonya_kore | asya | guney_amerika
    distance: all | yurtici | yakin | orta | uzak
    """
    dests = filter_destinations(region=region, distance=distance, query=query)
    return _dump(
        {
            "available_regions": REGION_LABELS,
            "available_distances": DISTANCE_LABELS,
            "count": len(dests),
            "destinations": [d.to_dict() for d in dests],
        }
    )


@mcp.tool()
def search_cheap_flights(
    destination: str,
    origin: str = "",
    depart_date: str = "",
    return_date: str = "",
    currency: str = "",
    max_stops: int | None = None,
) -> str:
    """
    Google Flights üzerinden CANLI en ucuz uçuşları arar.
    İstanbul gibi çift havalimanlı şehirlerde IST ve SAW'ı paralel tarar; aktarmalı ucuz uçuşları önceliklendirir
    ve Enuygun, Ucuzabilet, Turna, Kiwi.com, Skyscanner, Skiplagged hazır rezervasyon linklerini döndürür.
    """
    p = load_profile()
    orig = origin.strip() or ",".join(p.home_airports)
    curr = currency.strip().upper() or p.currency
    res = search_flights(
        origin=orig,
        destination=destination,
        depart_date=depart_date.strip() or None,
        return_date=return_date.strip() or None,
        currency=curr,
        max_stops=max_stops,
        student_mode=p.student_mode,
    )
    return _dump(res)


@mcp.tool()
def plan_student_trip_package(
    region: str = "vizesiz",
    distance: str = "all",
    days: int = 5,
    depart_date: str = "",
    max_budget: float | None = None,
    accommodation_tier: str = "hostel",
    include_car: bool = False,
    live_flight_lookup: bool = True,
    limit: int = 5,
) -> str:
    """
    Uçak + Hostel/Pansiyon/Otel + Günlük Yemek/Ulaşım (+ opsiyonel Araç Kiralama) toplam öğrenci bütçesini hesaplar
    ve seçilen bölge/mesafedeki en ucuz paketleri sıralar.
    """
    res = plan_student_trips(
        region=region,
        distance=distance,
        days=days,
        depart_date=depart_date.strip() or None,
        max_budget=max_budget,
        accommodation_tier=accommodation_tier,
        include_car=include_car,
        live_flight_lookup=live_flight_lookup,
        limit=limit,
    )
    return _dump(res)


@mcp.tool()
def search_stays_and_car_rentals(
    destination: str,
    checkin: str = "",
    nights: int = 4,
    adults: int = 1,
    include_car: bool = True,
) -> str:
    """
    Bir şehir/havalimanı kodu için öğrenci dostu hostel, pansiyon, ekonomik otel ve araç kiralama
    maliyet analizini ve Hostelworld, Agoda, Booking, Otelz, Enuygun, Yolcu360, DiscoverCars linklerini döndürür.
    """
    p = load_profile()
    res = search_stays_and_cars(
        destination=destination,
        checkin=checkin.strip() or None,
        nights=nights,
        adults=adults,
        include_car=include_car,
        currency=p.currency,
    )
    return _dump(res)


@mcp.tool()
def scan_live_deals_and_campaigns(
    query: str = "",
    region: str = "all",
    limit: int = 15,
) -> str:
    """
    Ucuza Uçak (TR), Travel-Dealz ve Secret Flying RSS akışlarından canlı kampanya ve hatalı fiyatlı biletleri (error fare) çeker.
    region: all | tr | global
    """
    return _dump(fetch_live_deals(query=query, region=region, limit=limit))


@mcp.tool()
def get_upcoming_holidays_and_bridge_days(
    country_code: str = "",
    months_ahead: int = 6,
) -> str:
    """
    Seçilen ülkenin (varsayılan TR) resmi tatillerini, 1-2 ay öncesinden erken rezervasyon penceresini
    ve izin birleştirme (bridge day) önerilerini döndürür.
    """
    p = load_profile()
    cc = country_code.strip().upper() or p.country_code
    holidays = get_upcoming_holidays(country_code=cc, months_ahead=months_ahead, lead_days=p.holiday_lead_days)
    return _dump({"country_code": cc, "count": len(holidays), "holidays": holidays})


@mcp.tool()
def generate_random_concept_escape(
    concept_id: str = "",
    use_next_holiday: bool = True,
    live_flight_lookup: bool = True,
) -> str:
    """
    Rastgele veya seçilen konseptte (balkan_weekend, japan_korea_hack, asia_backpacker, id_card_caucasus, turkey_escape)
    yaklaşan resmi tatile hizalı öğrenci seyahat planı oluşturur.
    """
    res = generate_random_concept_trip(
        concept_id=concept_id.strip() or None,
        use_next_holiday=use_next_holiday,
        live_flight_lookup=live_flight_lookup,
    )
    res["available_concepts"] = CONCEPTS
    return _dump(res)


@mcp.tool()
def send_travel_digest_email(
    recipient_email: str = "",
    concept_id: str = "",
    use_next_holiday: bool = True,
    dry_run: bool = False,
) -> str:
    """
    Konseptli HTML seyahat bülteni (uçuş + hostel paketi + canlı kampanyalar + yaklaşan tatiller) üretir,
    yerel HTML önizlemesini kaydeder ve SMTP ayarlıysa (ve dry_run=False ise) e-posta gönderir.
    """
    res = send_concept_digest_email(
        recipient_email=recipient_email.strip() or None,
        concept_id=concept_id.strip() or None,
        use_next_holiday=use_next_holiday,
        dry_run=dry_run,
    )
    return _dump(res)


@mcp.tool()
def track_flight_route(
    origin: str,
    destination: str,
    depart_date: str,
    target_price_try: float,
    return_date: str = "",
    max_stops: int = 2,
    notes: str = "",
) -> str:
    """Bir uçuş rotasını fiyat alarmı takibine ekler (hedef TRY fiyatın altına düşerse bildirim üretir)."""
    item = add_tracked_route(
        origin=origin,
        destination=destination,
        depart_date=depart_date,
        target_price_try=target_price_try,
        return_date=return_date.strip() or None,
        max_stops=max_stops,
        notes=notes,
    )
    return _dump(item)


@mcp.tool()
def list_tracked_flight_routes() -> str:
    """Takip edilen tüm uçuş rotalarını listeler."""
    return _dump({"routes": list_tracked_routes(active_only=True)})


@mcp.tool()
def remove_tracked_flight_route(route_id: int) -> str:
    """Takip listesinden bir rotayı siler."""
    return _dump({"deleted": delete_tracked_route(route_id), "route_id": route_id})


@mcp.tool()
def check_price_alerts_now() -> str:
    """Takip listesindeki tüm rotaların canlı fiyatını şimdi kontrol eder."""
    hits = check_tracked_routes_once(notify=True)
    return _dump({"triggered_count": len(hits), "triggered": hits})


@mcp.tool()
def get_route_price_history(origin: str, destination: str) -> str:
    """Belirli bir rota için SQLite'da kaydedilmiş geçmiş fiyat noktalarını döndürür."""
    return _dump({"history": get_price_history(origin, destination)})


@mcp.tool()
def compare_tour_vs_diy_plan(
    destination_code: str = "TYO",
    days: int = 8,
    live_rt_flight_try: float | None = None,
    round_trip_threshold_try: float = 30000.0,
) -> str:
    """
    Tatilsepeti / Jolly / Etstur tur fiyatları ile Bireysel (DIY) öğrenci planını karşılaştırır.
    Uçak bileti gidiş-dönüş eşiğini (varsayılan 30.000 TL) aşıyorsa otomatik bütçe uyarısı verir.
    """
    return _dump(
        compare_tour_vs_diy(
            destination_code=destination_code,
            days=days,
            live_rt_flight_try=live_rt_flight_try,
            round_trip_threshold_try=round_trip_threshold_try,
        )
    )


@mcp.tool()
def get_travel_hacks_and_sources() -> str:
    """Japonya/Asya aktarma hackleri, öğrenci indirimleri, hatalı bilet kuralları ve kampanya sitelerini döndürür."""
    return _dump({"hacks": TRAVEL_HACKS, "sources": DEAL_SOURCES})


def run() -> None:
    mcp.run()


if __name__ == "__main__":
    run()
