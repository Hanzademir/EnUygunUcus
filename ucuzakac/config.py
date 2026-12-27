"""UcuzaKaç kullanıcı profili, lokasyon, bütçe ve SMTP ayarları."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

APP_DIR = Path.home() / ".ucuzakac"
CONFIG_PATH = APP_DIR / "config.json"
DB_PATH = APP_DIR / "ucuzakac.db"
PREVIEW_DIR = APP_DIR / "email_previews"


class SmtpConfig(BaseModel):
    host: str = Field(default_factory=lambda: os.getenv("SMTP_HOST", "smtp.gmail.com"))
    port: int = Field(default_factory=lambda: int(os.getenv("SMTP_PORT", "587")))
    user: str = Field(default_factory=lambda: os.getenv("SMTP_USER", ""))
    password: str = Field(default_factory=lambda: os.getenv("SMTP_PASSWORD", ""))
    from_name: str = Field(default_factory=lambda: os.getenv("SMTP_FROM_NAME", "UcuzaKaç Seyahat Radarı"))
    recipient_email: str = Field(default_factory=lambda: os.getenv("DIGEST_RECIPIENT_EMAIL", ""))


class UserProfile(BaseModel):
    country_code: str = Field(
        default_factory=lambda: os.getenv("UCUZAKAC_COUNTRY", "TR").upper(),
        description="Tatil takvimi ve pasaport bazlı vizesiz rota için ülke kodu (ör. TR, DE, GB, US).",
    )
    home_city: str = Field(
        default_factory=lambda: os.getenv("UCUZAKAC_HOME_CITY", "Istanbul"),
        description="Kalkış şehri (ör. Istanbul, Ankara, Izmir, Antalya).",
    )
    home_airports: list[str] = Field(
        default_factory=lambda: [
            x.strip().upper()
            for x in os.getenv("UCUZAKAC_HOME_AIRPORTS", "IST,SAW").split(",")
            if x.strip()
        ],
        description="Kalkış havalimanı kodları (İstanbul için IST ve SAW birlikte taranır).",
    )
    currency: str = Field(
        default_factory=lambda: os.getenv("UCUZAKAC_CURRENCY", "TRY").upper(),
        description="Fiyat gösterim para birimi (TRY, EUR, USD).",
    )
    student_mode: bool = Field(
        default_factory=lambda: os.getenv("UCUZAKAC_STUDENT_MODE", "true").lower() == "true",
        description="Öğrenci bütçesi modu: aktarmalı ucuz uçuşları ve hostel/pansiyonları önceliklendirir.",
    )
    max_budget_try: int = Field(
        default_factory=lambda: int(os.getenv("UCUZAKAC_MAX_BUDGET_TRY", "25000")),
        description="Toplam seyahat (uçak + konaklama) için varsayılan tavan bütçe (TRY).",
    )
    prefer_connecting_if_cheaper: bool = True
    digest_schedule: Literal["off", "daily", "weekly", "monthly"] = Field(
        default_factory=lambda: os.getenv("DIGEST_SCHEDULE", "weekly").lower()  # type: ignore[arg-type]
    )
    holiday_lead_days: int = Field(
        default_factory=lambda: int(os.getenv("DIGEST_HOLIDAY_LEAD_DAYS", "45")),
        description="Resmi tatilden kaç gün önce fırsat e-postası/bildirimi oluşturulsun (ör. 30 veya 60).",
    )
    smtp: SmtpConfig = Field(default_factory=SmtpConfig)


def ensure_app_dirs() -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)


def load_profile() -> UserProfile:
    ensure_app_dirs()
    if CONFIG_PATH.exists():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            return UserProfile.model_validate(raw)
        except Exception:
            pass
    profile = UserProfile()
    save_profile(profile)
    return profile


def save_profile(profile: UserProfile) -> UserProfile:
    ensure_app_dirs()
    CONFIG_PATH.write_text(
        json.dumps(profile.model_dump(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return profile


TURKEY_AIRPORTS: dict[str, list[str]] = {
    "istanbul": ["IST", "SAW"],
    "ankara": ["ESB"],
    "izmir": ["ADB"],
    "antalya": ["AYT"],
    "adana": ["COV"],
    "mersin": ["COV"],
    "trabzon": ["TZX"],
    "gaziantep": ["GZT"],
    "kayseri": ["ASR"],
    "mugla": ["DLM", "BJV"],
    "bodrum": ["BJV"],
    "dalaman": ["DLM"],
    "bursa": ["YEI", "SAW"],
    "samsun": ["SZF"],
    "van": ["VAN"],
    "diyarbakir": ["DIY"],
    "erzurum": ["ERZ"],
    "konya": ["KYA"],
    "eskisehir": ["AOE", "SAW"],
}


def resolve_city_airports(city_or_code: str) -> list[str]:
    clean = city_or_code.strip()
    if not clean:
        return ["IST", "SAW"]
    if "," in clean:
        return [c.strip().upper() for c in clean.split(",") if c.strip()]
    if len(clean) == 3 and clean.isalpha():
        return [clean.upper()]
    normalized = (
        clean.replace("İ", "i")
        .replace("I", "i")
        .lower()
        .replace("\u0307", "")
        .replace("ı", "i")
        .replace("ğ", "g")
        .replace("ü", "u")
        .replace("ş", "s")
        .replace("ö", "o")
        .replace("ç", "c")
    )
    return TURKEY_AIRPORTS.get(normalized, [clean[:3].upper()])
