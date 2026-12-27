"""UcuzaKaç Rich CLI arayüzü: mcp, desktop, web, scan, plan, mail, holidays."""

from __future__ import annotations

import argparse
import json
import sys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ucuzakac import __app_name__, __version__
from ucuzakac.config import load_profile, resolve_city_airports, save_profile
from ucuzakac.services.deals import fetch_live_deals
from ucuzakac.services.flights import search_flights
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.mailer import send_concept_digest_email
from ucuzakac.services.planner import generate_random_concept_trip, plan_student_trips

console = Console()


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="ucuzakac",
        description="UcuzaKaç — Türkiye tabanlı öğrenci bütçesi dostu ucuz seyahat radarı & MCP",
    )
    sub = parser.add_subparsers(dest="cmd")

    sub.add_parser("mcp", help="MCP sunucusunu (stdio) başlatır")
    sub.add_parser("desktop", help="Windows sistem tepsisi + masaüstü pop-up radarını başlatır")

    p_web = sub.add_parser("web", help="Sadece Web Dashboard sunucusunu başlatır")
    p_web.add_argument("--port", type=int, default=8765)

    p_flight = sub.add_parser("flight", help="Canlı en ucuz uçuş ara")
    p_flight.add_argument("destination", help="Varış IATA kodu (ör. BEG, NRT, KIX, BKK, TBS)")
    p_flight.add_argument("--origin", default="")
    p_flight.add_argument("--date", default="")
    p_flight.add_argument("--ret", default="")

    p_plan = sub.add_parser("plan", help="Öğrenci bütçesi tam paket (uçak + hostel + günlük) planla")
    p_plan.add_argument("--region", default="vizesiz", help="vizesiz, balkanlar, japonya_kore, asya, kafkasya, yurtici")
    p_plan.add_argument("--days", type=int, default=5)
    p_plan.add_argument("--no-live", action="store_true")

    sub.add_parser("deals", help="Canlı kampanya ve error fare radarını tara")
    sub.add_parser("holidays", help="Yaklaşan resmi tatilleri ve izin birleştirme günlerini göster")

    p_mail = sub.add_parser("mail", help="Konseptli HTML seyahat bülteni oluştur / gönder")
    p_mail.add_argument("--to", default="")
    p_mail.add_argument("--concept", default="")
    p_mail.add_argument("--dry-run", action="store_true")

    p_setup = sub.add_parser("setup", help="Lokasyon, ülke ve bütçe profilini güncelle")
    p_setup.add_argument("--city", default="")
    p_setup.add_argument("--country", default="")
    p_setup.add_argument("--currency", default="")
    p_setup.add_argument("--email", default="")

    args = parser.parse_args()

    if args.cmd == "mcp":
        from ucuzakac.mcp_server import run as run_mcp
        run_mcp()
        return

    if args.cmd == "desktop":
        from ucuzakac.desktop import run as run_desktop
        run_desktop()
        return

    if args.cmd == "web":
        import uvicorn
        from ucuzakac.web.app import app
        console.print(Panel.fit(f"[bold cyan]{__app_name__} v{__version__}[/bold cyan]\nDashboard: http://127.0.0.1:{args.port}\nMini Pop-up: http://127.0.0.1:{args.port}/popup"))
        uvicorn.run(app, host="127.0.0.1", port=args.port)
        return

    if args.cmd == "flight":
        p = load_profile()
        res = search_flights(
            origin=args.origin or ",".join(p.home_airports),
            destination=args.destination,
            depart_date=args.date or None,
            return_date=args.ret or None,
            currency=p.currency,
        )
        t = Table(title=f"✈️ {res['origin_airports']} → {res['destination_name']} ({res['depart_date']})")
        t.add_column("Fiyat", style="bold green")
        t.add_column("Kalkış")
        t.add_column("Havayolu")
        t.add_column("Aktarma")
        t.add_column("Süre")
        for f in res["flights"][:8]:
            t.add_row(f["price_fmt"], f["origin"], f["airline_str"], f["stops_label"], f["duration_str"])
        console.print(t)
        for note in res["hack_notes"]:
            console.print(f"[yellow]{note}[/yellow]")
        return

    if args.cmd == "plan":
        res = plan_student_trips(region=args.region, days=args.days, live_flight_lookup=not args.no_live, limit=6)
        t = Table(title=f"🎒 Öğrenci Paketleri — {args.region.upper()} ({res['depart_date']} → {res['return_date']})")
        t.add_column("Destinasyon", style="bold cyan")
        t.add_column("Vize")
        t.add_column("Uçak")
        t.add_column("Hostel")
        t.add_column("Toplam (Yemek Dahil)", style="bold orange1")
        for pkg in res["packages"]:
            live_tag = "🟢" if pkg["flight"]["is_live"] else "🔵"
            t.add_row(
                f"{pkg['city']}, {pkg['country']}",
                pkg["visa_status"],
                f"{live_tag} {pkg['flight']['price_fmt']}",
                pkg["accommodation"]["total_fmt"],
                pkg["totals"]["grand_total_fmt"],
            )
        console.print(t)
        return

    if args.cmd == "deals":
        res = fetch_live_deals(limit=12)
        t = Table(title="🔥 Canlı Kampanya & Hatalı Bilet Radarı")
        t.add_column("Kaynak", style="bold orange1")
        t.add_column("Başlık", style="white")
        for d in res["deals"]:
            t.add_row(d["source"], d["title"])
        console.print(t)
        return

    if args.cmd == "holidays":
        p = load_profile()
        hols = get_upcoming_holidays(p.country_code, months_ahead=8, lead_days=p.holiday_lead_days)
        t = Table(title=f"📅 Yaklaşan Resmi Tatiller ({p.country_code})")
        t.add_column("Tarih", style="cyan")
        t.add_column("Tatil")
        t.add_column("Kalan")
        t.add_column("İzin Birleştirme / Durum")
        for h in hols:
            t.add_row(f"{h['date']} ({h['weekday']})", h["local_name"], f"{h['days_until']} gün", h["bridge_tip"])
        console.print(t)
        return

    if args.cmd == "mail":
        res = send_concept_digest_email(recipient_email=args.to or None, concept_id=args.concept or None, dry_run=args.dry_run)
        console.print_json(json.dumps(res, ensure_ascii=False))
        return

    if args.cmd == "setup":
        p = load_profile()
        if args.city:
            p.home_city = args.city
            p.home_airports = resolve_city_airports(args.city)
        if args.country:
            p.country_code = args.country.upper()
        if args.currency:
            p.currency = args.currency.upper()
        if args.email:
            p.smtp.recipient_email = args.email
        save_profile(p)
        console.print("[green]Profil güncellendi![/green]", p.model_dump(exclude={"smtp"}))
        return

    parser.print_help()
    sys.exit(0)


if __name__ == "__main__":
    main()
