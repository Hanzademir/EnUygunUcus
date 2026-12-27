"""Ülke bazlı resmi tatil, uzun hafta sonu ve izin birleştirme (bridge day) takvimi."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import httpx

# Nager.Date çevrimdışı olursa Türkiye 2026-2027 resmi + dini bayram yedeği
TR_FALLBACK_HOLIDAYS: list[dict[str, str]] = [
    {"date": "2026-01-01", "localName": "Yılbaşı", "name": "New Year's Day"},
    {"date": "2026-03-20", "localName": "Ramazan Bayramı 1. Gün", "name": "Eid al-Fitr Day 1"},
    {"date": "2026-03-21", "localName": "Ramazan Bayramı 2. Gün", "name": "Eid al-Fitr Day 2"},
    {"date": "2026-03-22", "localName": "Ramazan Bayramı 3. Gün", "name": "Eid al-Fitr Day 3"},
    {"date": "2026-04-23", "localName": "Ulusal Egemenlik ve Çocuk Bayramı", "name": "National Sovereignty Day"},
    {"date": "2026-05-01", "localName": "Emek ve Dayanışma Günü", "name": "Labour Day"},
    {"date": "2026-05-19", "localName": "Atatürk'ü Anma, Gençlik ve Spor Bayramı", "name": "Youth and Sports Day"},
    {"date": "2026-05-27", "localName": "Kurban Bayramı 1. Gün", "name": "Eid al-Adha Day 1"},
    {"date": "2026-05-28", "localName": "Kurban Bayramı 2. Gün", "name": "Eid al-Adha Day 2"},
    {"date": "2026-05-29", "localName": "Kurban Bayramı 3. Gün", "name": "Eid al-Adha Day 3"},
    {"date": "2026-05-30", "localName": "Kurban Bayramı 4. Gün", "name": "Eid al-Adha Day 4"},
    {"date": "2026-07-15", "localName": "Demokrasi ve Millî Birlik Günü", "name": "Democracy Day"},
    {"date": "2026-08-30", "localName": "Zafer Bayramı", "name": "Victory Day"},
    {"date": "2026-10-29", "localName": "Cumhuriyet Bayramı", "name": "Republic Day"},
    {"date": "2027-01-01", "localName": "Yılbaşı", "name": "New Year's Day"},
    {"date": "2027-03-09", "localName": "Ramazan Bayramı 1. Gün", "name": "Eid al-Fitr Day 1"},
    {"date": "2027-03-10", "localName": "Ramazan Bayramı 2. Gün", "name": "Eid al-Fitr Day 2"},
    {"date": "2027-03-11", "localName": "Ramazan Bayramı 3. Gün", "name": "Eid al-Fitr Day 3"},
    {"date": "2027-04-23", "localName": "Ulusal Egemenlik ve Çocuk Bayramı", "name": "National Sovereignty Day"},
    {"date": "2027-05-01", "localName": "Emek ve Dayanışma Günü", "name": "Labour Day"},
    {"date": "2027-05-16", "localName": "Kurban Bayramı 1. Gün", "name": "Eid al-Adha Day 1"},
    {"date": "2027-05-17", "localName": "Kurban Bayramı 2. Gün", "name": "Eid al-Adha Day 2"},
    {"date": "2027-05-18", "localName": "Kurban Bayramı 3. Gün", "name": "Eid al-Adha Day 3"},
    {"date": "2027-05-19", "localName": "Atatürk'ü Anma, Gençlik ve Spor Bayramı", "name": "Youth and Sports Day"},
    {"date": "2027-07-15", "localName": "Demokrasi ve Millî Birlik Günü", "name": "Democracy Day"},
    {"date": "2027-08-30", "localName": "Zafer Bayramı", "name": "Victory Day"},
    {"date": "2027-10-29", "localName": "Cumhuriyet Bayramı", "name": "Republic Day"},
]

WEEKDAY_TR = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def fetch_public_holidays(country_code: str = "TR", year: int | None = None) -> list[dict[str, Any]]:
    cc = country_code.upper().strip() or "TR"
    target_year = year or date.today().year
    try:
        url = f"https://date.nager.at/api/v3/PublicHolidays/{target_year}/{cc}"
        resp = httpx.get(url, timeout=6.0)
        if resp.status_code == 200:
            data = resp.json()
            if isinstance(data, list) and data:
                return data
    except Exception:
        pass

    if cc == "TR":
        return [h for h in TR_FALLBACK_HOLIDAYS if h["date"].startswith(str(target_year))]
    return []


def get_upcoming_holidays(
    country_code: str = "TR",
    months_ahead: int = 6,
    lead_days: int = 45,
) -> list[dict[str, Any]]:
    """Önümüzdeki tatilleri, izin birleştirme (bridge day) önerilerini ve erken rezervasyon penceresini döndürür."""
    today = date.today()
    horizon = today + timedelta(days=months_ahead * 31)

    years = sorted({today.year, horizon.year})
    raw_holidays: list[dict[str, Any]] = []
    for y in years:
        raw_holidays.extend(fetch_public_holidays(country_code, y))

    # Tekrarlanan tarihleri temizle ve sırala
    seen: set[str] = set()
    upcoming: list[dict[str, Any]] = []
    for h in sorted(raw_holidays, key=lambda x: x.get("date", "")):
        d_str = h.get("date", "")
        if not d_str or d_str in seen:
            continue
        seen.add(d_str)
        try:
            d = date.fromisoformat(d_str)
        except ValueError:
            continue
        if not (today <= d <= horizon):
            continue

        days_until = (d - today).days
        wd = d.weekday()  # 0=Mon .. 6=Sun

        # İzin birleştirme (bridge-day) ve önerilen gidiş-dönüş penceresi
        if wd == 0:  # Pazartesi
            rec_depart = d - timedelta(days=2)  # Cumartesi
            rec_return = d
            bridge_note = "Hafta sonu ile doğal 3 günlük tatil! Cuma izin alırsan 4 gün."
            suggested_days = 3
        elif wd == 1:  # Salı
            rec_depart = d - timedelta(days=3)  # Cumartesi
            rec_return = d
            bridge_note = "Pazartesi 1 gün izin alarak 4 günlük uzun kaçamak yapabilirsin!"
            suggested_days = 4
        elif wd == 3:  # Perşembe
            rec_depart = d
            rec_return = d + timedelta(days=3)  # Pazar
            bridge_note = "Cuma 1 gün izin alarak 4 günlük uzun kaçamak yapabilirsin!"
            suggested_days = 4
        elif wd == 4:  # Cuma
            rec_depart = d
            rec_return = d + timedelta(days=2)  # Pazar
            bridge_note = "Hafta sonu ile doğal 3 günlük tatil! Perşembe izinle 4 gün."
            suggested_days = 3
        else:
            rec_depart = d
            rec_return = d + timedelta(days=3)
            bridge_note = "2 gün izinle 5 günlük orta/uzak rota planlanabilir."
            suggested_days = 4

        # Eğer önerilen kalkış bugünden eskiyse bugünden 1 gün sonraya kaydır
        if rec_depart < today:
            rec_depart = today + timedelta(days=1)
            rec_return = rec_depart + timedelta(days=suggested_days)

        in_booking_window = max(7, lead_days - 20) <= days_until <= (lead_days + 35)
        booking_status = (
            "🔥 TAM ZAMANI (Erken rezervasyon penceresinde!)"
            if in_booking_window
            else ("⚡ Çok yakın — son dakika fırsatlarına bak" if days_until < 25 else "📅 Takibe al — ideal alım penceresi yaklaşıyor")
        )

        upcoming.append(
            {
                "date": d_str,
                "weekday": WEEKDAY_TR[wd],
                "local_name": h.get("localName") or h.get("name"),
                "name": h.get("name", ""),
                "country_code": country_code.upper(),
                "days_until": days_until,
                "suggested_depart": rec_depart.isoformat(),
                "suggested_return": rec_return.isoformat(),
                "suggested_days": suggested_days,
                "bridge_tip": bridge_note,
                "in_booking_window": in_booking_window,
                "booking_status": booking_status,
            }
        )
    return upcoming
