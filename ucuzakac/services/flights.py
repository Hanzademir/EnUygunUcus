"""Canlı uçuş arama motoru (Google Flights + IST/SAW çift havalimanı + aktarma hackleri + TR/Global deep-linkler)."""

from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta
from typing import Any

import httpx
from fast_flights import FlightQuery, Passengers, create_query, parser

from ucuzakac.config import resolve_city_airports
from ucuzakac.data.destinations import find_destination_by_code
from ucuzakac.database import record_price_point
from ucuzakac.services.currency import convert, eur_to, format_money

_DS1_RE = re.compile(r"AF_initDataCallback\(\{key: 'ds:1'.*?\}\);", re.S)
_COOKIES = {
    "SOCS": "CAESHAgBEhJnd3NfMjAyMzA4MTAtMF9SQzIaAmVuIAEaBgiAo_CmBg",
    "CONSENT": "YES+",
}
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
}


def build_flight_booking_links(
    origin: str,
    destination: str,
    depart_date: str,
    return_date: str | None = None,
) -> list[dict[str, str]]:
    """Türkiye ve global en ucuz uçuş karşılaştırma siteleri için hazır arama linkleri üretir."""
    o = origin.upper()
    d = destination.upper()
    dep_compact = depart_date.replace("-", "")
    ret_compact = return_date.replace("-", "") if return_date else ""

    # Google Flights link
    gf_q = f"Flights from {o} to {d} on {depart_date}" + (f" through {return_date}" if return_date else "")
    gf_url = f"https://www.google.com/travel/flights?q={gf_q.replace(' ', '%20')}&curr=TRY"

    # Skyscanner
    sky_dep = depart_date.replace("-", "")[2:]  # YYMMDD
    sky_ret = f"/{return_date.replace('-', '')[2:]}" if return_date else ""
    sky_url = f"https://www.skyscanner.com.tr/tasima/ucak-bileti/{o.lower()}/{d.lower()}/{sky_dep}{sky_ret}/"

    # Kiwi.com (Self-transfer / aktarmalı ucuz hack motoru)
    kiwi_ret = return_date if return_date else "no-return"
    kiwi_url = f"https://www.kiwi.com/tr/search/results/{o}/{d}/{depart_date}/{kiwi_ret}?sortBy=price"

    # Enuygun
    enuygun_url = (
        f"https://www.enuygun.com/ucak-bileti/arama/{o.lower()}-{d.lower()}/"
        f"?gidis={depart_date}" + (f"&donus={return_date}" if return_date else "") + "&yetiskin=1&sinif=ekonomi"
    )

    # Ucuzabilet
    dd_parts = depart_date.split("-")
    ub_date = f"{dd_parts[2]}.{dd_parts[1]}.{dd_parts[0]}" if len(dd_parts) == 3 else depart_date
    ub_url = f"https://www.ucuzabilet.com/dis-hat-arama-sonuc?from={o}&to={d}&ddate={ub_date}&adult=1"

    # Turna (Akıllı Uçuş — farklı havayolu aktarma kombinasyonları)
    turna_url = f"https://www.turna.com/ucak-bileti/{o.lower()}-{d.lower()}?gidis={depart_date}" + (
        f"&donus={return_date}" if return_date else ""
    )

    # Skiplagged (Hidden City hack)
    skip_url = f"https://skiplagged.com/flights/{o}/{d}/{depart_date}" + (f"/{return_date}" if return_date else "")

    return [
        {"provider": "Google Flights", "tag": "canli", "url": gf_url},
        {"provider": "Kiwi.com (Aktarmalı/Self-Transfer Hack)", "tag": "hack", "url": kiwi_url},
        {"provider": "Skyscanner TR", "tag": "karsilastir", "url": sky_url},
        {"provider": "Enuygun (TR Banka/Taksit)", "tag": "tr", "url": enuygun_url},
        {"provider": "Turna (Akıllı Uçuş)", "tag": "tr-hack", "url": turna_url},
        {"provider": "Ucuzabilet", "tag": "tr", "url": ub_url},
        {"provider": "Skiplagged (Hidden-City)", "tag": "hack", "url": skip_url},
    ]


def _fmt_dt(sdt: Any) -> str:
    try:
        y, m, day = sdt.date
        hh, mm = sdt.time
        return f"{y:04d}-{m:02d}-{day:02d} {hh:02d}:{mm:02d}"
    except Exception:
        return ""


def _fetch_single_airport_pair(
    origin: str,
    destination: str,
    depart_date: str,
    return_date: str | None = None,
    currency: str = "TRY",
    adults: int = 1,
    max_stops: int | None = None,
) -> list[dict[str, Any]]:
    """Tek bir havalimanı çifti için Google Flights'tan canlı uçuş çeker."""
    legs = [FlightQuery(date=depart_date, from_airport=origin, to_airport=destination, max_stops=max_stops)]
    trip_type = "one-way"
    if return_date:
        legs.append(FlightQuery(date=return_date, from_airport=destination, to_airport=origin, max_stops=max_stops))
        trip_type = "round-trip"

    query = create_query(
        flights=legs,
        trip=trip_type,
        seat="economy",
        passengers=Passengers(adults=adults),
        currency=currency.upper(),
    )

    resp = httpx.get(
        "https://www.google.com/travel/flights",
        params=query.params(),
        cookies=_COOKIES,
        headers=_HEADERS,
        follow_redirects=True,
        timeout=12.0,
    )
    if resp.status_code != 200:
        return []

    m = _DS1_RE.search(resp.text)
    if not m:
        return []

    parsed = parser.parse_js(m.group(0))
    results: list[dict[str, Any]] = []
    for item in parsed:
        price_val = float(getattr(item, "price", 0) or 0)
        if price_val <= 0:
            continue
        segs = getattr(item, "flights", []) or []
        stops = max(0, len(segs) - 1)
        total_dur_min = sum(int(getattr(s, "duration", 0) or 0) for s in segs)
        layover_airports = [
            getattr(s.to_airport, "code", "")
            for s in segs[:-1]
            if getattr(s, "to_airport", None)
        ]
        airlines = list(getattr(item, "airlines", []) or [])
        dep_time = _fmt_dt(segs[0].departure) if segs else depart_date
        arr_time = _fmt_dt(segs[-1].arrival) if segs else ""

        results.append(
            {
                "origin": origin,
                "destination": destination,
                "depart_date": depart_date,
                "return_date": return_date,
                "trip_type": trip_type,
                "price": round(price_val, 2),
                "currency": currency.upper(),
                "price_fmt": format_money(price_val, currency.upper()),
                "airlines": airlines,
                "airline_str": " + ".join(airlines) if airlines else "Bilinmeyen",
                "stops": stops,
                "stops_label": "Direkt" if stops == 0 else f"{stops} Aktarma ({', '.join(layover_airports)})",
                "layover_airports": layover_airports,
                "duration_min": total_dur_min,
                "duration_str": f"{total_dur_min // 60}s {total_dur_min % 60}dk" if total_dur_min else "-",
                "departure": dep_time,
                "arrival": arr_time,
                "source": "Google Flights (Canlı)",
            }
        )
    return results


def search_flights(
    origin: str = "IST,SAW",
    destination: str = "BEG",
    depart_date: str | None = None,
    return_date: str | None = None,
    currency: str = "TRY",
    adults: int = 1,
    max_stops: int | None = None,
    student_mode: bool = True,
    record_history: bool = True,
) -> dict[str, Any]:
    """
    Canlı uçuş araması yapar.
    İstanbul gibi çoklu havalimanlı şehirlerde IST ve SAW'ı paralel tarar.
    Öğrenci modunda aktarmalı daha ucuz uçuşları en başa sıralar.
    """
    dep = depart_date or (date.today() + timedelta(days=35)).isoformat()
    origins = resolve_city_airports(origin)
    dest_info = find_destination_by_code(destination)
    dest_codes = [dest_info.code] if dest_info else resolve_city_airports(destination)

    # Uzun mesafe Japonya için TYO yerine NRT ve KIX'i kontrol et (Google Flights'ta IATA havalimanı daha kararlıdır)
    if dest_codes == ["TYO"]:
        dest_codes = ["NRT", "HND"]

    pairs = [(o, d) for o in origins[:2] for d in dest_codes[:2]]
    all_flights: list[dict[str, Any]] = []
    errors: list[str] = []

    with ThreadPoolExecutor(max_workers=min(4, len(pairs))) as pool:
        futs = {
            pool.submit(
                _fetch_single_airport_pair,
                o,
                d,
                dep,
                return_date,
                currency,
                adults,
                max_stops,
            ): (o, d)
            for o, d in pairs
        }
        for fut in as_completed(futs):
            o, d = futs[fut]
            try:
                all_flights.extend(fut.result())
            except Exception as exc:
                errors.append(f"{o}->{d}: {exc}")

    # Fiyata göre sırala (öğrenci modunda direkt/aktarmalı ayrımı yapmadan en ucuz en üstte!)
    all_flights.sort(key=lambda x: (x["price"], x["stops"], x["duration_min"]))

    # Eğer canlı sonuç dönmezse tipik referans tahmini + hazır linkler sun
    is_live = len(all_flights) > 0
    estimated_price: float | None = None
    if not is_live and dest_info:
        base_eur = dest_info.typical_rt_flight_eur if return_date else round(dest_info.typical_rt_flight_eur * 0.56, 1)
        estimated_price = eur_to(base_eur, currency)
    elif is_live:
        cheapest = all_flights[0]
        if record_history:
            price_try = convert(cheapest["price"], currency, "TRY")
            record_price_point(
                origin=cheapest["origin"],
                destination=cheapest["destination"],
                depart_date=dep,
                price_try=price_try,
                airline=cheapest["airline_str"],
                stops=cheapest["stops"],
            )

    # Aktarma / Self-Transfer Hack önerisi
    hack_notes: list[str] = []
    if dest_info:
        if dest_info.self_transfer_hubs:
            hubs = ", ".join(dest_info.self_transfer_hubs[:4])
            hack_notes.append(
                f"💡 Aktarma / Bölünmüş Bilet Hacki: {dest_info.city} için {hubs} üzerinden "
                f"({', '.join(dest_info.cheap_airlines[:3])}) aktarmalı veya Kiwi.com self-transfer ile çok daha ucuza inebilirsin."
            )
        hack_notes.append(f"🎒 Öğrenci İpucu: {dest_info.student_tip}")

    primary_origin = origins[0]
    primary_dest = dest_codes[0]

    return {
        "origin_airports": origins,
        "destination": primary_dest,
        "destination_name": f"{dest_info.city}, {dest_info.country}" if dest_info else primary_dest,
        "depart_date": dep,
        "return_date": return_date,
        "currency": currency.upper(),
        "is_live": is_live,
        "count": len(all_flights),
        "cheapest": all_flights[0] if all_flights else None,
        "estimated_reference": (
            {
                "price": estimated_price,
                "price_fmt": format_money(estimated_price, currency),
                "note": "Canlı veri geçici olarak alınamadı; kampanyalı sezon referans tahmini gösteriliyor.",
            }
            if estimated_price is not None
            else None
        ),
        "flights": all_flights[:15],
        "booking_links": build_flight_booking_links(primary_origin, primary_dest, dep, return_date),
        "hack_notes": hack_notes,
        "errors": errors,
    }
