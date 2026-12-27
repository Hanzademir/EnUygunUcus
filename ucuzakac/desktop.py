"""Windows Sistem Tepsisi (System Tray) + Mini Pop-up Radar + Arka Plan Zamanlayıcı."""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
import time
import webbrowser
from pathlib import Path

import pystray
import uvicorn
from PIL import Image, ImageDraw

from ucuzakac.services.mailer import send_concept_digest_email
from ucuzakac.services.planner import generate_random_concept_trip
from ucuzakac.services.scheduler import (
    check_tracked_routes_once,
    create_background_scheduler,
    show_windows_toast,
)
from ucuzakac.web.app import app

HOST = os.getenv("UCUZAKAC_HOST", "127.0.0.1")
PORT = int(os.getenv("UCUZAKAC_PORT", "8765"))
BASE_URL = f"http://{HOST}:{PORT}"
LOGO_PATH = Path(__file__).resolve().parents[1] / "assets" / "logo.png"


def _load_tray_icon() -> Image.Image:
    if LOGO_PATH.exists():
        return Image.open(LOGO_PATH).resize((64, 64), Image.Resampling.LANCZOS)
    img = Image.new("RGBA", (64, 64), (11, 18, 32, 255))
    draw = ImageDraw.Draw(img)
    draw.ellipse((8, 8, 56, 56), outline=(6, 182, 212, 255), width=4)
    draw.polygon([(20, 40), (46, 20), (34, 46)], fill=(249, 115, 22, 255))
    return img


def _open_app_window(url: str, width: int = 1220, height: int = 820) -> None:
    """Edge/Chrome uygulama modunda (adres çubuksuz şık masaüstü penceresi) açar; yoksa tarayıcıda açar."""
    candidates = [
        shutil.which("msedge"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        shutil.which("chrome"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    for exe in candidates:
        if exe and Path(exe).exists():
            try:
                subprocess.Popen(
                    [exe, f"--app={url}", f"--window-size={width},{height}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
            except Exception:
                pass
    webbrowser.open(url)


def _start_web_server() -> None:
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")


def run() -> None:
    # 1. FastAPI sunucusunu arka planda başlat
    server_thread = threading.Thread(target=_start_web_server, daemon=True)
    server_thread.start()
    time.sleep(1.0)

    # 2. Zamanlayıcıyı başlat
    scheduler = create_background_scheduler()
    scheduler.start()

    show_windows_toast(
        "UcuzaKaç Sistem Tepsisinde Hazır!",
        "Sağ alttaki ikona tıklayarak Mini Pop-up Radarı veya Tam Paneli açabilirsin.",
    )

    def open_popup(_icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        _open_app_window(f"{BASE_URL}/popup", width=410, height=650)

    def open_dashboard(_icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        _open_app_window(BASE_URL, width=1240, height=840)

    def random_escape_toast(_icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        def _worker() -> None:
            trip = generate_random_concept_trip(live_flight_lookup=False)
            pkgs = trip["plan"].get("packages", [])
            if pkgs:
                top = pkgs[0]
                show_windows_toast(
                    f"Rastgele Kaçış: {top['city']} ({top['totals']['grand_total_fmt']})",
                    f"{top['days']} gün • {top['visa_status']} • {top['depart_date']}",
                )
        threading.Thread(target=_worker, daemon=True).start()

    def scan_alerts(_icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        def _worker() -> None:
            hits = check_tracked_routes_once(notify=True)
            if not hits:
                show_windows_toast("UcuzaKaç Fiyat Taraması", "Takip edilen rotalar kontrol edildi; yeni düşüş yok.")
        threading.Thread(target=_worker, daemon=True).start()

    def send_digest(_icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        def _worker() -> None:
            res = send_concept_digest_email(live_flight_lookup=False)
            show_windows_toast("UcuzaKaç Bülteni", res["status"])
        threading.Thread(target=_worker, daemon=True).start()

    def quit_app(icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        scheduler.shutdown(wait=False)
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("🎯 Mini Pop-up Radarı Aç", open_popup, default=True),
        pystray.MenuItem("✈️ Tam Masaüstü Panelini Aç", open_dashboard),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("🎲 Rastgele Ucuz Rota Öner", random_escape_toast),
        pystray.MenuItem("🔥 Fiyat Alarmlarını Şimdi Tara", scan_alerts),
        pystray.MenuItem("📧 Konsept Bülten Oluştur/Gönder", send_digest),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("❌ Çıkış", quit_app),
    )

    icon = pystray.Icon("UcuzaKac", _load_tray_icon(), "UcuzaKaç — Ucuz Seyahat Radarı", menu)
    # İlk açılışta mini pop-up radar penceresini de göster
    _open_app_window(f"{BASE_URL}/popup", width=410, height=650)
    icon.run()


if __name__ == "__main__":
    run()
