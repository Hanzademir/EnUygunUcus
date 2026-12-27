"""Rutin tarayıcı, fiyat alarmı kontrolü ve Windows masaüstü bildirimi (Toast) zamanlayıcısı."""

from __future__ import annotations

import subprocess
import sys
from typing import Any

from apscheduler.schedulers.background import BackgroundScheduler

from ucuzakac.config import load_profile
from ucuzakac.database import list_tracked_routes, log_alert
from ucuzakac.services.currency import convert, format_money
from ucuzakac.services.flights import search_flights
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.mailer import send_concept_digest_email


def show_windows_toast(title: str, message: str) -> None:
    """Windows'ta ekstra kütüphane gerektirmeden yerel masaüstü bildirimi gösterir."""
    if sys.platform != "win32":
        return
    safe_title = title.replace("'", " ").replace('"', " ")[:80]
    safe_msg = message.replace("'", " ").replace('"', " ")[:180]
    ps_script = f"""
    [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
    [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
    $template = '<toast><visual><binding template="ToastText02"><text id="1">{safe_title}</text><text id="2">{safe_msg}</text></binding></visual></toast>'
    $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
    $xml.LoadXml($template)
    $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('UcuzaKac').Show($toast)
    """
    try:
        subprocess.Popen(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


def check_tracked_routes_once(notify: bool = True) -> list[dict[str, Any]]:
    """Takip listesindeki tüm rotaları tarar ve hedef fiyatın altına düşenleri bildirir."""
    routes = list_tracked_routes(active_only=True)
    triggered: list[dict[str, Any]] = []
    for r in routes:
        res = search_flights(
            origin=r["origin"],
            destination=r["destination"],
            depart_date=r["depart_date"],
            return_date=r.get("return_date"),
            currency="TRY",
            max_stops=r.get("max_stops"),
            record_history=True,
        )
        ch = res.get("cheapest")
        if not ch:
            continue
        price_try = convert(float(ch["price"]), ch["currency"], "TRY")
        if price_try <= float(r["target_price_try"]):
            hit = {
                "route_id": r["id"],
                "route": f"{r['origin']} → {r['destination']}",
                "depart_date": r["depart_date"],
                "found_price_try": price_try,
                "target_price_try": r["target_price_try"],
                "airline": ch["airline_str"],
            }
            triggered.append(hit)
            log_alert(
                kind="price_drop",
                title=f"🔥 Fiyat Düştü: {hit['route']} ({format_money(price_try, 'TRY')})",
                payload=hit,
            )
            if notify:
                show_windows_toast(
                    f"UcuzaKaç Fiyat Alarmı: {hit['route']}",
                    f"{format_money(price_try, 'TRY')} ({ch['airline_str']}) — Hedefin altinda!",
                )
    return triggered


def check_holiday_booking_window(notify: bool = True) -> list[dict[str, Any]]:
    """Yaklaşan resmi tatil 1-2 ay öncesine girdiyse bildirim/bülten tetikler."""
    profile = load_profile()
    holidays = get_upcoming_holidays(profile.country_code, months_ahead=4, lead_days=profile.holiday_lead_days)
    in_window = [h for h in holidays if h["in_booking_window"]]
    if in_window and notify:
        h = in_window[0]
        show_windows_toast(
            f"UcuzaKaç Tatil Radarı: {h['local_name']}",
            f"{h['days_until']} gun kaldi! Erken rezervasyon penceresindesin ({h['suggested_depart']}).",
        )
    return in_window


def create_background_scheduler() -> BackgroundScheduler:
    """Arka planda çalışan rutin zamanlayıcıyı oluşturur."""
    profile = load_profile()
    scheduler = BackgroundScheduler()

    # Her 6 saatte bir takip edilen rotaları kontrol et
    scheduler.add_job(check_tracked_routes_once, "interval", hours=6, id="price_alerts", replace_existing=True)

    # Her gün sabah 10:00'da yaklaşan tatil penceresini kontrol et
    scheduler.add_job(check_holiday_booking_window, "cron", hour=10, minute=0, id="holiday_check", replace_existing=True)

    # E-posta bülteni zamanlaması
    if profile.digest_schedule == "daily":
        scheduler.add_job(send_concept_digest_email, "cron", hour=9, minute=30, id="email_digest", replace_existing=True)
    elif profile.digest_schedule == "weekly":
        scheduler.add_job(
            send_concept_digest_email,
            "cron",
            day_of_week="mon",
            hour=9,
            minute=30,
            id="email_digest",
            replace_existing=True,
        )
    elif profile.digest_schedule == "monthly":
        scheduler.add_job(
            send_concept_digest_email,
            "cron",
            day=1,
            hour=9,
            minute=30,
            id="email_digest",
            replace_existing=True,
        )

    return scheduler
