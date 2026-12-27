"""Canlı döviz kuru servisi (open.er-api.com) + çevrimdışı yedek."""

from __future__ import annotations

import time
from typing import Any

import httpx

# 6 saatlik bellek içi önbellek
_CACHE: dict[str, Any] = {"ts": 0.0, "rates_from_eur": None}
_FALLBACK_EUR_RATES: dict[str, float] = {
    "EUR": 1.0,
    "TRY": 42.5,
    "USD": 1.08,
    "GBP": 0.85,
    "JPY": 165.0,
}


def get_eur_rates() -> dict[str, float]:
    """1 EUR cinsinden güncel kurları döndürür."""
    now = time.time()
    if _CACHE["rates_from_eur"] and (now - _CACHE["ts"]) < 21600:
        return _CACHE["rates_from_eur"]

    try:
        resp = httpx.get("https://open.er-api.com/v6/latest/EUR", timeout=6.0)
        if resp.status_code == 200:
            data = resp.json()
            rates = data.get("rates", {})
            if "TRY" in rates and "USD" in rates:
                _CACHE["rates_from_eur"] = rates
                _CACHE["ts"] = now
                return rates
    except Exception:
        pass

    return _FALLBACK_EUR_RATES


def eur_to(amount_eur: float, currency: str = "TRY") -> float:
    rates = get_eur_rates()
    rate = float(rates.get(currency.upper(), _FALLBACK_EUR_RATES.get(currency.upper(), 1.0)))
    return round(amount_eur * rate, 2)


def convert(amount: float, from_currency: str, to_currency: str = "TRY") -> float:
    f = from_currency.upper()
    t = to_currency.upper()
    if f == t:
        return round(amount, 2)
    rates = get_eur_rates()
    f_rate = float(rates.get(f, _FALLBACK_EUR_RATES.get(f, 1.0)))
    t_rate = float(rates.get(t, _FALLBACK_EUR_RATES.get(t, 1.0)))
    if f_rate <= 0:
        return round(amount, 2)
    return round((amount / f_rate) * t_rate, 2)


def format_money(amount: float, currency: str = "TRY") -> str:
    symbols = {"TRY": "₺", "EUR": "€", "USD": "$", "GBP": "£"}
    sym = symbols.get(currency.upper(), currency.upper() + " ")
    formatted = f"{amount:,.0f}".replace(",", ".")
    return f"{formatted} {sym}" if currency.upper() == "TRY" else f"{sym}{formatted}"
