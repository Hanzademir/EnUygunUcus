"""Konseptli HTML seyahat bülteni oluşturucu ve SMTP (Gmail/Outlook/Özel) e-posta gönderici."""

from __future__ import annotations

import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any

from ucuzakac.config import PREVIEW_DIR, ensure_app_dirs, load_profile
from ucuzakac.database import log_alert
from ucuzakac.services.deals import fetch_live_deals
from ucuzakac.services.holidays import get_upcoming_holidays
from ucuzakac.services.planner import generate_random_concept_trip


def render_digest_html(
    concept_trip: dict[str, Any],
    deals: list[dict[str, Any]],
    upcoming_holidays: list[dict[str, Any]],
    country_code: str = "TR",
) -> tuple[str, str]:
    """Konseptli seyahat bülteni için (subject, html_body) üretir."""
    concept = concept_trip["concept"]
    holiday = concept_trip.get("holiday_aligned")
    plan = concept_trip["plan"]
    packages = plan.get("packages", [])

    subject_prefix = f"[{holiday['local_name']} Fırsatı] " if holiday else "[UcuzaKaç Radarı] "
    subject = f"{subject_prefix}{concept['title']} ({plan['depart_date']} — {plan['days']} Gün)"

    pkg_cards = []
    for p in packages[:4]:
        live_badge = (
            '<span style="background:#065f46;color:#6ee7b7;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:600;">CANLI FİYAT</span>'
            if p["flight"]["is_live"]
            else '<span style="background:#1e3a5f;color:#93c5fd;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:600;">SEZON TAHMİNİ</span>'
        )
        flight_link = p["links"]["flights"][0]["url"] if p["links"]["flights"] else "#"
        stay_link = p["links"]["stays"][0]["url"] if p["links"]["stays"] else "#"
        pkg_cards.append(
            f"""
            <div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:18px;margin-bottom:14px;">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                <h3 style="margin:0;color:#f9fafb;font-size:18px;">✈️ {p['city']}, {p['country']} ({p['code']})</h3>
                {live_badge}
              </div>
              <p style="margin:4px 0 10px 0;color:#9ca3af;font-size:13px;">
                🛂 <strong>{p['visa_note']}</strong> &nbsp;|&nbsp; 📅 {p['depart_date']} → {p['return_date']} ({p['days']} gün / {p['nights']} gece)
              </p>
              <table style="width:100%;border-collapse:collapse;font-size:13px;color:#e5e7eb;margin-bottom:10px;">
                <tr>
                  <td style="padding:5px 0;color:#9ca3af;">Uçak ({p['flight']['origin']} → {p['flight']['destination']}):</td>
                  <td style="padding:5px 0;text-align:right;font-weight:600;">{p['flight']['price_fmt']} <span style="color:#9ca3af;font-weight:400;">({p['flight']['summary']})</span></td>
                </tr>
                <tr>
                  <td style="padding:5px 0;color:#9ca3af;">{p['accommodation']['tier']} ({p['nights']} gece):</td>
                  <td style="padding:5px 0;text-align:right;font-weight:600;">{p['accommodation']['total_fmt']} <span style="color:#9ca3af;font-weight:400;">({p['accommodation']['per_night_fmt']}/gece)</span></td>
                </tr>
                <tr>
                  <td style="padding:5px 0;color:#9ca3af;">Yemek & Şehir İçi Tahmini:</td>
                  <td style="padding:5px 0;text-align:right;">{p['daily_expenses']['total_fmt']}</td>
                </tr>
                <tr style="border-top:1px solid #374151;">
                  <td style="padding:8px 0 2px 0;color:#38bdf8;font-weight:700;font-size:15px;">TOPLAM ÖĞRENCİ BÜTÇESİ:</td>
                  <td style="padding:8px 0 2px 0;text-align:right;color:#fb923c;font-weight:800;font-size:16px;">{p['totals']['grand_total_fmt']}</td>
                </tr>
              </table>
              <p style="margin:8px 0 12px 0;padding:10px;background:#0f172a;border-left:3px solid #06b6d4;color:#cbd5e1;font-size:12px;border-radius:6px;">
                🎒 <strong>Öğrenci Hacki:</strong> {p['student_tip']}
              </p>
              <div>
                <a href="{flight_link}" style="display:inline-block;background:#06b6d4;color:#0b1220;text-decoration:none;padding:8px 14px;border-radius:8px;font-weight:700;font-size:12px;margin-right:8px;">Uçuşları Gör →</a>
                <a href="{stay_link}" style="display:inline-block;background:#1f2937;color:#f3f4f6;text-decoration:none;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;border:1px solid #374151;">Hostel & Pansiyon →</a>
              </div>
            </div>
            """
        )

    deal_rows = []
    for d in deals[:6]:
        deal_rows.append(
            f"""
            <li style="margin-bottom:8px;">
              <span style="color:#fb923c;font-weight:700;font-size:11px;">[{d['source']}]</span>
              <a href="{d['link']}" style="color:#38bdf8;text-decoration:none;font-weight:600;">{d['title']}</a>
            </li>
            """
        )

    holiday_rows = []
    for h in upcoming_holidays[:4]:
        holiday_rows.append(
            f"""
            <li style="margin-bottom:6px;color:#d1d5db;font-size:13px;">
              <strong>{h['date']} ({h['weekday']}) — {h['local_name']}</strong>
              ({h['days_until']} gün kaldı) → <span style="color:#6ee7b7;">{h['bridge_tip']}</span>
            </li>
            """
        )

    holiday_banner = ""
    if holiday:
        holiday_banner = f"""
        <div style="background:linear-gradient(135deg,#0f766e,#0e7490);padding:14px 18px;border-radius:12px;margin-bottom:18px;color:#ecfeff;">
          <div style="font-size:12px;text-transform:uppercase;letter-spacing:1px;opacity:0.9;">Yaklaşan Resmi Tatil Hizalaması ({country_code})</div>
          <div style="font-size:17px;font-weight:700;margin-top:4px;">📅 {holiday['local_name']} — {holiday['date']} ({holiday['days_until']} gün kaldı)</div>
          <div style="font-size:13px;margin-top:4px;">{holiday['bridge_tip']}</div>
        </div>
        """

    html = f"""<!doctype html>
<html lang="tr">
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="margin:0;padding:24px;background:#030712;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;color:#f9fafb;">
  <div style="max-width:680px;margin:0 auto;background:#0b1220;border:1px solid #1e293b;border-radius:18px;overflow:hidden;">
    <div style="padding:26px 24px;background:linear-gradient(135deg,#0b1220 0%,#162447 60%,#1f2937 100%);border-bottom:1px solid #1e293b;">
      <div style="color:#06b6d4;font-weight:800;font-size:13px;letter-spacing:1.2px;text-transform:uppercase;">✈️ UCUZAKAÇ SEYAHAT RADARI</div>
      <h1 style="margin:8px 0 6px 0;font-size:24px;color:#ffffff;">{concept['title']}</h1>
      <p style="margin:0;color:#cbd5e1;font-size:14px;">{concept['subtitle']}</p>
    </div>

    <div style="padding:22px 24px;">
      {holiday_banner}

      <h2 style="font-size:16px;color:#38bdf8;margin:0 0 12px 0;">🎒 Seçilmiş En Ucuz Öğrenci Paketleri</h2>
      {''.join(pkg_cards)}

      <div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:16px;margin-top:18px;">
        <h2 style="font-size:15px;color:#fb923c;margin:0 0 10px 0;">🔥 Canlı Kampanya & Hatalı Bilet Radarı</h2>
        <ul style="margin:0;padding-left:18px;font-size:13px;line-height:1.5;">
          {''.join(deal_rows) if deal_rows else '<li style="color:#9ca3af;">Şu an yeni RSS kampanyası bulunamadı.</li>'}
        </ul>
      </div>

      <div style="background:#111827;border:1px solid #1f2937;border-radius:14px;padding:16px;margin-top:14px;">
        <h2 style="font-size:15px;color:#6ee7b7;margin:0 0 10px 0;">📅 Yaklaşan Resmi Tatiller ({country_code})</h2>
        <ul style="margin:0;padding-left:18px;line-height:1.5;">
          {''.join(holiday_rows) if holiday_rows else '<li style="color:#9ca3af;">Yaklaşan tatil verisi bulunamadı.</li>'}
        </ul>
      </div>
    </div>

    <div style="padding:16px 24px;background:#070c16;border-top:1px solid #1e293b;color:#64748b;font-size:12px;text-align:center;">
      UcuzaKaç • Öğrenci Bütçesi Dostu Açık Kaynak Seyahat MCP & Masaüstü Radarı
    </div>
  </div>
</body>
</html>"""
    return subject, html


def send_concept_digest_email(
    recipient_email: str | None = None,
    concept_id: str | None = None,
    use_next_holiday: bool = True,
    live_flight_lookup: bool = True,
    dry_run: bool = False,
) -> dict[str, Any]:
    """
    Konseptli HTML bülteni oluşturur, yerel önizleme dosyasına kaydeder ve SMTP ayarlıysa (ve dry_run=False ise) gönderir.
    """
    ensure_app_dirs()
    profile = load_profile()
    to_addr = (recipient_email or profile.smtp.recipient_email).strip()

    concept_trip = generate_random_concept_trip(
        concept_id=concept_id,
        use_next_holiday=use_next_holiday,
        live_flight_lookup=live_flight_lookup,
    )
    deals_data = fetch_live_deals(limit=8)
    holidays = get_upcoming_holidays(profile.country_code, months_ahead=6, lead_days=profile.holiday_lead_days)

    subject, html = render_digest_html(
        concept_trip=concept_trip,
        deals=deals_data.get("deals", []),
        upcoming_holidays=holidays,
        country_code=profile.country_code,
    )

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    preview_file: Path = PREVIEW_DIR / f"digest_{ts}.html"
    preview_file.write_text(html, encoding="utf-8")

    sent = False
    status_msg = "Önizleme oluşturuldu."

    if not dry_run:
        if not to_addr:
            status_msg = "Alıcı e-posta adresi ayarlanmamış; sadece yerel HTML önizlemesi kaydedildi."
        elif not profile.smtp.user or not profile.smtp.password:
            status_msg = "SMTP kullanıcı/şifre (.env veya Ayarlar) eksik; sadece yerel HTML önizlemesi kaydedildi."
        else:
            try:
                msg = MIMEMultipart("alternative")
                msg["Subject"] = subject
                msg["From"] = f"{profile.smtp.from_name} <{profile.smtp.user}>"
                msg["To"] = to_addr
                msg.attach(MIMEText(html, "html", "utf-8"))

                with smtplib.SMTP(profile.smtp.host, profile.smtp.port, timeout=15) as server:
                    server.starttls()
                    server.login(profile.smtp.user, profile.smtp.password)
                    server.sendmail(profile.smtp.user, [to_addr], msg.as_string())
                sent = True
                status_msg = f"E-posta başarıyla gönderildi -> {to_addr}"
            except Exception as exc:
                status_msg = f"SMTP gönderim hatası: {exc} (HTML önizlemesi yine de kaydedildi)"

    log_alert(
        kind="email_digest" if sent else "email_preview",
        title=subject,
        recipient=to_addr,
        payload={"preview_path": str(preview_file), "sent": sent},
    )

    return {
        "sent": sent,
        "recipient": to_addr,
        "subject": subject,
        "status": status_msg,
        "preview_path": str(preview_file),
        "concept": concept_trip["concept"]["title"],
    }
