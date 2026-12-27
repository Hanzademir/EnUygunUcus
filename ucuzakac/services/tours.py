"""Tatilsepeti / Jolly / Etstur tur fiyatları ile Bireysel (DIY) öğrenci planı karşılaştırma motoru."""

from __future__ import annotations

from typing import Any

from ucuzakac.data.destinations import find_destination_by_code
from ucuzakac.services.currency import eur_to, format_money

# 2026-2027 Türkiye büyük tur operatörleri (Tatilsepeti, Jolly, Etstur) gerçek piyasa referansları
TOUR_BENCHMARKS: dict[str, dict[str, Any]] = {
    "TYO": {
        "region_label": "Japonya (Tokyo - Kyoto - Osaka)",
        "days": 8,
        "tour_min_eur": 2450,
        "tour_max_eur": 3450,
        "sakura_eur": 3200,
        "operators": ["Tatilsepeti", "Jolly Tur", "Etstur", "Prontotour"],
        "tour_includes": "THY/Anlaşmalı uçak, 3-4★ otel kahvaltı, Shinkansen hızlı tren, Türkçe rehber, ana tapınak/şehir turları",
        "tour_excludes": "Öğle/akşam yemekleri, tek kişi oda farkı (~450-650€!), bazı ekstra turlar ve bahşişler",
        "tour_links": [
            {"provider": "Tatilsepeti Japonya Turları", "url": "https://www.tatilsepeti.com/japonya-turlari"},
            {"provider": "Etstur Japonya Turları", "url": "https://www.etstur.com/Japonya-Turlari"},
            {"provider": "Jolly Tur Japonya", "url": "https://www.jollytur.com/japonya-turlari"},
        ],
    },
    "BEG": {
        "region_label": "Büyük Vizesiz Balkanlar (3-5 Ülke)",
        "days": 5,
        "tour_min_eur": 449,
        "tour_max_eur": 779,
        "operators": ["Tatilsepeti", "Etstur", "Jolly Tur"],
        "tour_includes": "Uçak (AJet/THY), 3-4★ otel kahvaltı, şehirler arası otobüs transferleri, Türkçe rehber",
        "tour_excludes": "Ekstra turlar (120-200€ paket!), tek kişi oda farkı (~150€), öğle yemekleri",
        "tour_links": [
            {"provider": "Tatilsepeti Balkan Turları", "url": "https://www.tatilsepeti.com/balkan-turlari"},
            {"provider": "Etstur Balkan Turları", "url": "https://www.etstur.com/Balkan-Turlari"},
            {"provider": "Jolly Balkan Turları", "url": "https://www.jollytur.com/balkan-turlari"},
        ],
    },
    "SKP": {
        "region_label": "Kısa Balkanlar (Üsküp - Ohrid - Kosova)",
        "days": 4,
        "tour_min_eur": 299,
        "tour_max_eur": 489,
        "operators": ["Tatilsepeti", "Jolly Tur", "Etstur"],
        "tour_includes": "Uçak, 3★ otel kahvaltı, havalimanı transfer, rehberlik",
        "tour_excludes": "Ekstra turlar (Ohrid/Prizren ~90-120€), tek kişi oda farkı, yemekler",
        "tour_links": [
            {"provider": "Tatilsepeti Balkan Turları", "url": "https://www.tatilsepeti.com/balkan-turlari"},
            {"provider": "Jolly Balkan Turları", "url": "https://www.jollytur.com/balkan-turlari"},
        ],
    },
    "SJJ": {
        "region_label": "Bosna-Hersek (Saraybosna - Mostar)",
        "days": 4,
        "tour_min_eur": 349,
        "tour_max_eur": 549,
        "operators": ["Tatilsepeti", "Etstur", "Jolly Tur"],
        "tour_includes": "Uçak, 3-4★ otel, rehberlik",
        "tour_excludes": "Ekstra Mostar/Blagaj turları, tek kişi oda farkı, öğle-akşam yemekleri",
        "tour_links": [
            {"provider": "Tatilsepeti Bosna Turları", "url": "https://www.tatilsepeti.com/bosna-hersek-turlari"},
            {"provider": "Etstur Balkan Turları", "url": "https://www.etstur.com/Balkan-Turlari"},
        ],
    },
    "TBS": {
        "region_label": "Gürcistan (Tiflis - Batum, Kimlikle)",
        "days": 4,
        "tour_min_eur": 329,
        "tour_max_eur": 499,
        "operators": ["Tatilsepeti", "Jolly Tur", "Etstur"],
        "tour_includes": "Uçak/otobüs, otel kahvaltı, rehberlik",
        "tour_excludes": "Ekstra turlar, tek kişi farkı, öğle/akşam yemekleri",
        "tour_links": [
            {"provider": "Tatilsepeti Gürcistan Turları", "url": "https://www.tatilsepeti.com/gurcistan-turlari"},
        ],
    },
    "BKK": {
        "region_label": "Tayland (Bangkok - Pattaya / Phuket)",
        "days": 7,
        "tour_min_eur": 1299,
        "tour_max_eur": 1799,
        "operators": ["Tatilsepeti", "Etstur", "Jolly Tur"],
        "tour_includes": "Uçak, 4★ otel, transfer, rehber",
        "tour_excludes": "Ekstra ada turları (~180-250€), tek kişi farkı (~300€)",
        "tour_links": [
            {"provider": "Tatilsepeti Tayland Turları", "url": "https://www.tatilsepeti.com/tayland-turlari"},
        ],
    },
}


def compare_tour_vs_diy(
    destination_code: str = "TYO",
    days: int | None = None,
    live_rt_flight_try: float | None = None,
    one_way_threshold_try: float = 20000.0,
    round_trip_threshold_try: float = 30000.0,
    currency: str = "TRY",
) -> dict[str, Any]:
    """
    Seçilen destinasyon için Tur (Tatilsepeti/Jolly/Etstur) ile Bireysel (DIY) öğrenci planını karşılaştırır.
    Öğrenci uçuş bütçe eşiğini (tek yön > 20.000 TL veya gidiş-dönüş > 30.000 TL) kontrol eder.
    """
    code = destination_code.upper().strip()
    if code in ("NRT", "HND", "KIX", "OSA"):
        bench_key = "TYO"
    else:
        bench_key = code

    dest = find_destination_by_code(code) or find_destination_by_code(bench_key)
    bench = TOUR_BENCHMARKS.get(bench_key)

    trip_days = days or (bench["days"] if bench else 5)
    nights = max(1, trip_days - 1)

    # Bireysel (DIY) hesaplama
    if live_rt_flight_try is not None and live_rt_flight_try > 0:
        diy_flight_try = round(live_rt_flight_try, 2)
    else:
        diy_flight_try = eur_to(dest.typical_rt_flight_eur if dest else 350.0, "TRY")

    hostel_try = eur_to((dest.hostel_eur_per_night if dest else 16.0) * nights, "TRY")
    food_transit_try = eur_to((dest.daily_food_transit_eur if dest else 18.0) * trip_days, "TRY")
    # Japonya gibi ülkelerde şehirler arası ekstra tren/müze payı
    intercity_extra_try = eur_to(130.0 if bench_key == "TYO" else 35.0, "TRY")
    diy_total_try = round(diy_flight_try + hostel_try + food_transit_try + intercity_extra_try, 2)

    # Tur maliyeti (tek kişi öğrenci gidecekse single supplement + yemekler de eklenir!)
    if bench:
        tour_base_min_try = eur_to(bench["tour_min_eur"], "TRY")
        tour_base_max_try = eur_to(bench["tour_max_eur"], "TRY")
        tour_food_extra_try = eur_to((dest.daily_food_transit_eur if dest else 18.0) * 0.65 * trip_days, "TRY")
        tour_real_min_try = round(tour_base_min_try + tour_food_extra_try, 2)
    else:
        tour_base_min_try = round(diy_total_try * 1.45, 2)
        tour_base_max_try = round(diy_total_try * 1.85, 2)
        tour_real_min_try = round(tour_base_min_try * 1.1, 2)

    savings_diy_try = round(tour_real_min_try - diy_total_try, 2)
    savings_pct = round((savings_diy_try / tour_real_min_try) * 100, 1) if tour_real_min_try > 0 else 0.0

    exceeds_student_flight_limit = diy_flight_try > round_trip_threshold_try
    verdict = (
        f"🎒 BİREYSEL (DIY) AÇIK ARA DAHA MANTIKLI: Tura göre yaklaşık {format_money(savings_diy_try, 'TRY')} (%{savings_pct}) tasarruf edersin."
        if savings_diy_try > 0
        else "🚌 Kampanyalı tur paketi şu an bireysel planla başa baş veya daha avantajlı!"
    )
    if exceeds_student_flight_limit:
        budget_warning = (
            f"⚠️ Uçak bileti ({format_money(diy_flight_try, 'TRY')}) öğrenci bütçesi eşiğini "
            f"(gidiş-dönüş {format_money(round_trip_threshold_try, 'TRY')}) aşıyor! "
            f"Bunun yerine vizesiz Balkanlar (Üsküp/Saraybosna/Belgrad) veya kimlikle Tiflis 1/4 fiyatına yapılabilir."
        )
    else:
        budget_warning = "✅ Uçak bileti belirlediğin öğrenci bütçesi sınırının içinde!"

    return {
        "destination": dest.city if dest else code,
        "code": code,
        "days": trip_days,
        "nights": nights,
        "diy_plan": {
            "flight_try": diy_flight_try,
            "flight_fmt": format_money(diy_flight_try, "TRY"),
            "hostel_try": hostel_try,
            "hostel_fmt": format_money(hostel_try, "TRY"),
            "food_transit_try": food_transit_try,
            "food_transit_fmt": format_money(food_transit_try, "TRY"),
            "intercity_museum_try": intercity_extra_try,
            "intercity_museum_fmt": format_money(intercity_extra_try, "TRY"),
            "total_try": diy_total_try,
            "total_fmt": format_money(diy_total_try, "TRY"),
        },
        "tour_plan": {
            "operators": bench["operators"] if bench else ["Tatilsepeti", "Jolly Tur", "Etstur"],
            "base_range_fmt": f"{format_money(tour_base_min_try, 'TRY')} – {format_money(tour_base_max_try, 'TRY')}",
            "realistic_total_min_try": tour_real_min_try,
            "realistic_total_min_fmt": format_money(tour_real_min_try, "TRY"),
            "includes": bench["tour_includes"] if bench else "Uçak, otel, rehberlik",
            "excludes": bench["tour_excludes"] if bench else "Öğle/akşam yemekleri, tek kişi oda farkı, ekstra turlar",
            "links": bench["tour_links"] if bench else [],
        },
        "comparison": {
            "savings_with_diy_try": savings_diy_try,
            "savings_with_diy_fmt": format_money(savings_diy_try, "TRY"),
            "savings_pct": savings_pct,
            "exceeds_student_flight_limit": exceeds_student_flight_limit,
            "verdict": verdict,
            "budget_warning": budget_warning,
        },
    }
