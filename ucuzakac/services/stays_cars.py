"""Öğrenci bütçeli otel, hostel, pansiyon ve araç kiralama tahmin + deep-link servisi."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any
from urllib.parse import quote_plus

from ucuzakac.data.destinations import Destination, find_destination_by_code
from ucuzakac.services.currency import eur_to, format_money


def build_stay_links(
    city: str,
    checkin: str,
    checkout: str,
    adults: int = 1,
    is_turkey: bool = False,
    is_asia: bool = False,
) -> list[dict[str, str]]:
    """En ucuz hostel, pansiyon ve bütçe otelleri için doğrudan sıralanmış arama linkleri üretir."""
    q_city = quote_plus(city)
    links: list[dict[str, str]] = [
        {
            "provider": "Hostelworld (Öğrenci Hostelleri)",
            "type": "hostel",
            "url": f"https://www.hostelworld.com/st/hostels/?search_keywords={q_city}&dateFrom={checkin}&dateTo={checkout}&number_of_guests={adults}",
        },
        {
            "provider": "Booking.com (En Ucuz Sıralı)",
            "type": "otel/pansiyon",
            "url": f"https://www.booking.com/searchresults.tr.html?ss={q_city}&checkin={checkin}&checkout={checkout}&group_adults={adults}&order=price",
        },
    ]
    if is_asia:
        links.insert(
            0,
            {
                "provider": "Agoda (Asya/Japonya En Ucuz!)",
                "type": "hostel/kapsul-otel",
                "url": f"https://www.agoda.com/search?city={q_city}&checkIn={checkin}&checkOut={checkout}&adults={adults}&sort=priceLowToHigh",
            },
        )
    if is_turkey:
        links.insert(
            0,
            {
                "provider": "Enuygun Otel & Pansiyon",
                "type": "pansiyon/otel",
                "url": f"https://www.enuygun.com/otel/arama/?q={q_city}&checkIn={checkin}&checkOut={checkout}&adults={adults}",
            },
        )
        links.append(
            {
                "provider": "Otelz (Ön Ödemesiz Pansiyon)",
                "type": "pansiyon",
                "url": f"https://www.otelz.com/arama?search={q_city}&checkin={checkin}&checkout={checkout}&adult={adults}",
            }
        )
        links.append(
            {
                "provider": "Tatilsepeti",
                "type": "otel",
                "url": f"https://www.tatilsepeti.com/arama?q={q_city}",
            }
        )
    return links


def build_car_rental_links(
    city: str,
    pickup_date: str,
    dropoff_date: str,
    is_turkey: bool = False,
) -> list[dict[str, str]]:
    """En ucuz araç kiralama karşılaştırma linkleri üretir."""
    q_city = quote_plus(city)
    links: list[dict[str, str]] = [
        {
            "provider": "DiscoverCars (Global En Ucuz)",
            "url": f"https://www.discovercars.com/?q={q_city}&pickDate={pickup_date}&dropDate={dropoff_date}",
        },
        {
            "provider": "Yolcu360 (TR & Global)",
            "url": f"https://yolcu360.com/tr/rent-a-car?search={q_city}",
        },
        {
            "provider": "Enuygun Araç Kiralama",
            "url": f"https://www.enuygun.com/arac-kiralama/?q={q_city}",
        },
    ]
    if is_turkey:
        # Türkiye içi Yolcu360 ve Enuygun'u öne al
        links = [links[1], links[2], links[0]]
    return links


def search_stays_and_cars(
    destination: str,
    checkin: str | None = None,
    nights: int = 4,
    adults: int = 1,
    include_car: bool = False,
    currency: str = "TRY",
) -> dict[str, Any]:
    """Destinasyon için öğrenci dostu hostel, pansiyon, otel ve araç kiralama bütçe analizi + canlı linkler."""
    ci_date = date.fromisoformat(checkin) if checkin else (date.today() + timedelta(days=30))
    co_date = ci_date + timedelta(days=max(1, nights))
    ci_str = ci_date.isoformat()
    co_str = co_date.isoformat()

    dest: Destination | None = find_destination_by_code(destination)
    city_name = dest.city if dest else destination
    is_turkey = (dest.country_code == "TR") if dest else False
    is_asia = (dest.region in ("asya", "japonya_kore", "orta_asya")) if dest else False

    hostel_night_eur = dest.hostel_eur_per_night if dest else 18.0
    hotel_night_eur = dest.budget_hotel_eur_per_night if dest else 45.0
    car_day_eur = dest.car_rental_eur_per_day if dest else 26.0

    hostel_total = eur_to(hostel_night_eur * nights, currency)
    hotel_total = eur_to(hotel_night_eur * nights, currency)
    car_total = eur_to(car_day_eur * nights, currency) if (include_car and car_day_eur > 0) else 0.0

    return {
        "destination": city_name,
        "country": dest.country if dest else "",
        "checkin": ci_str,
        "checkout": co_str,
        "nights": nights,
        "adults": adults,
        "currency": currency,
        "estimates": {
            "hostel_or_pansiyon": {
                "per_night": eur_to(hostel_night_eur, currency),
                "per_night_fmt": format_money(eur_to(hostel_night_eur, currency), currency),
                "total": hostel_total,
                "total_fmt": format_money(hostel_total, currency),
                "note": "Öğrenci bütçesi önerisi (temiz hostel / pansiyon / kapsül otel)",
            },
            "budget_hotel": {
                "per_night": eur_to(hotel_night_eur, currency),
                "per_night_fmt": format_money(eur_to(hotel_night_eur, currency), currency),
                "total": hotel_total,
                "total_fmt": format_money(hotel_total, currency),
                "note": "Ekonomik 2-3 yıldızlı özel odalı otel",
            },
            "car_rental": {
                "included": include_car,
                "per_day": eur_to(car_day_eur, currency) if car_day_eur > 0 else 0,
                "per_day_fmt": format_money(eur_to(car_day_eur, currency), currency) if car_day_eur > 0 else "Önerilmez (toplu taşıma/tekne)",
                "total": car_total,
                "total_fmt": format_money(car_total, currency) if car_total > 0 else "0",
                "per_person_if_4_friends": format_money(car_total / 4, currency) if car_total > 0 else "0",
            },
        },
        "stay_links": build_stay_links(city_name, ci_str, co_str, adults, is_turkey, is_asia),
        "car_links": build_car_rental_links(city_name, ci_str, co_str, is_turkey),
        "student_tip": dest.student_tip if dest else "Agoda/Hostelworld mobil uygulamasından ve ücretsiz iptalli seçeneklerden karşılaştır.",
    }
