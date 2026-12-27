"""2026 Türkiye (Bordo Pasaport) vizesiz yurt dışı & yurt içi öğrenci dostu destinasyon veritabanı."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class Destination:
    code: str                     # Primary IATA airport code
    alt_codes: tuple[str, ...]    # Alternative airport codes
    city: str
    country: str
    country_code: str
    region: str                   # yurtici, balkanlar, kafkasya, ortadogu, orta_asya, asya, japonya_kore, guney_amerika
    distance_band: str            # yurtici, yakin (1-3h), orta (3-6h), uzak (7h+)
    flight_hours_from_ist: float
    visa_status_tr: str           # vizesiz, kimlikle, k_eta, kapida_ucretsiz, kapida_vize, yurtici
    visa_note: str
    hostel_eur_per_night: float   # Ortalama temiz öğrenci hosteli / pansiyonu (EUR)
    budget_hotel_eur_per_night: float
    daily_food_transit_eur: float # Öğrenci günlük yemek + şehir içi ulaşım (EUR)
    car_rental_eur_per_day: float # Ekonomik sınıf günlük araç kiralama tahmini (EUR)
    typical_rt_flight_eur: float  # Tipik kampanyalı gidiş-dönüş uçak bileti referansı (EUR)
    cheap_airlines: tuple[str, ...]
    self_transfer_hubs: tuple[str, ...]  # Aktarmalı/bölünmüş bilet hack hubları
    best_months: tuple[int, ...]
    vibe_tags: tuple[str, ...]
    student_tip: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


DESTINATIONS: list[Destination] = [
    # ==================== BALKANLAR (VİZESİZ, YAKIN) ====================
    Destination(
        code="BEG", alt_codes=(), city="Belgrad", country="Sırbistan", country_code="RS",
        region="balkanlar", distance_band="yakin", flight_hours_from_ist=1.7,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz (Bordo pasaport)",
        hostel_eur_per_night=15, budget_hotel_eur_per_night=38, daily_food_transit_eur=18,
        car_rental_eur_per_day=22, typical_rt_flight_eur=95,
        cheap_airlines=("AJet", "Pegasus", "Air Serbia"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("gece-hayati", "tarih", "ucuz", "hafta-sonu"),
        student_tip="SAW çıkışlı AJet ve Pegasus kampanyalarında gidiş-dönüş 70-90€ bandına düşer; şehir içi otobüsler ücretsiz/çok ucuzdur.",
    ),
    Destination(
        code="SJJ", alt_codes=(), city="Saraybosna", country="Bosna-Hersek", country_code="BA",
        region="balkanlar", distance_band="yakin", flight_hours_from_ist=1.8,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=13, budget_hotel_eur_per_night=34, daily_food_transit_eur=15,
        car_rental_eur_per_day=24, typical_rt_flight_eur=90,
        cheap_airlines=("Pegasus", "AJet", "THY"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("tarih", "yemek", "doga", "hafta-sonu"),
        student_tip="Başçarşı'da börek ve cevapi ile günlük yemek 10€ altında kalır; Mostar'a tren bileti ~7€.",
    ),
    Destination(
        code="TIA", alt_codes=(), city="Tiran", country="Arnavutluk", country_code="AL",
        region="balkanlar", distance_band="yakin", flight_hours_from_ist=1.6,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=32, daily_food_transit_eur=15,
        car_rental_eur_per_day=20, typical_rt_flight_eur=85,
        cheap_airlines=("Pegasus", "AJet", "Wizz Air"),
        self_transfer_hubs=(),
        best_months=(5, 6, 9, 10),
        vibe_tags=("deniz", "ucuz", "roadtrip", "balkanlar"),
        student_tip="Yazın güney sahilleri (Ksamil/Saranda) için Tiran'dan 4 arkadaş araç kiralamak en ucuz yol.",
    ),
    Destination(
        code="SKP", alt_codes=(), city="Üsküp", country="Kuzey Makedonya", country_code="MK",
        region="balkanlar", distance_band="yakin", flight_hours_from_ist=1.3,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=11, budget_hotel_eur_per_night=28, daily_food_transit_eur=13,
        car_rental_eur_per_day=21, typical_rt_flight_eur=75,
        cheap_airlines=("Pegasus", "AJet", "Wizz Air"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("en-ucuz", "tarih", "ohrid", "hafta-sonu"),
        student_tip="Avrupa'nın en ucuz vizesiz başkentlerinden biri; Ohrid Gölü'ne otobüsle 3 saatte geçip pansiyonda 12€'ya kalabilirsin.",
    ),
    Destination(
        code="PRN", alt_codes=(), city="Priştine", country="Kosova", country_code="XK",
        region="balkanlar", distance_band="yakin", flight_hours_from_ist=1.4,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=30, daily_food_transit_eur=12,
        car_rental_eur_per_day=22, typical_rt_flight_eur=80,
        cheap_airlines=("Pegasus", "AJet"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("en-ucuz", "kahve", "prizren"),
        student_tip="Prizren günübirlik gezisi şart; espresso 1€, yerel yemekler öğrenci dostu.",
    ),

    # ==================== KAFKASYA (KİMLİKLE VİZESİZ, YAKIN) ====================
    Destination(
        code="TBS", alt_codes=(), city="Tiflis", country="Gürcistan", country_code="GE",
        region="kafkasya", distance_band="yakin", flight_hours_from_ist=2.3,
        visa_status_tr="kimlikle", visa_note="Yeni çipli TC kimlik ile 1 yıla kadar vizesiz (seyahat sağlık sigortası gerekir)",
        hostel_eur_per_night=10, budget_hotel_eur_per_night=28, daily_food_transit_eur=14,
        car_rental_eur_per_day=25, typical_rt_flight_eur=85,
        cheap_airlines=("Pegasus", "AJet", "Georgian Airways"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("kimlikle", "yemek", "kafkaslar", "en-ucuz"),
        student_tip="Pasaport harcı bile ödemeden sadece kimlikle gidebilirsin! Metro kartı ve haçapuri aşırı ucuz.",
    ),
    Destination(
        code="BUS", alt_codes=(), city="Batum", country="Gürcistan", country_code="GE",
        region="kafkasya", distance_band="yakin", flight_hours_from_ist=2.0,
        visa_status_tr="kimlikle", visa_note="Yeni çipli TC kimlik ile vizesiz",
        hostel_eur_per_night=11, budget_hotel_eur_per_night=30, daily_food_transit_eur=14,
        car_rental_eur_per_day=26, typical_rt_flight_eur=80,
        cheap_airlines=("THY", "Pegasus (RZV/TZX aktarmalı kara geçişi)"),
        self_transfer_hubs=("TZX", "RZV"),
        best_months=(6, 7, 8, 9),
        vibe_tags=("kimlikle", "deniz", "hafta-sonu"),
        student_tip="Süper hack: Rize-Artvin (RZV) veya Trabzon (TZX) iç hat uçuşu alıp Havaş/otobüsle Sarp sınırından yürüyerek geçmek çok daha ucuz olabilir!",
    ),
    Destination(
        code="GYD", alt_codes=(), city="Bakü", country="Azerbaycan", country_code="AZ",
        region="kafkasya", distance_band="yakin", flight_hours_from_ist=2.8,
        visa_status_tr="kimlikle", visa_note="Yeni çipli TC kimlik veya pasaport ile 90 gün vizesiz",
        hostel_eur_per_night=11, budget_hotel_eur_per_night=32, daily_food_transit_eur=15,
        car_rental_eur_per_day=28, typical_rt_flight_eur=110,
        cheap_airlines=("AJet", "Pegasus", "AZAL"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("kimlikle", "modern", "tarih"),
        student_tip="AJet'in Ankara (ESB) ve SAW çıkışlı Bakü kampanyaları 90€ civarına düşebiliyor.",
    ),

    # ==================== ORTA DOĞU & KUZEY AFRİKA (VİZESİZ / KAPIDA) ====================
    Destination(
        code="AMM", alt_codes=(), city="Amman", country="Ürdün", country_code="JO",
        region="ortadogu", distance_band="yakin", flight_hours_from_ist=2.4,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=14, budget_hotel_eur_per_night=38, daily_food_transit_eur=20,
        car_rental_eur_per_day=24, typical_rt_flight_eur=130,
        cheap_airlines=("Pegasus", "AJet", "Royal Jordanian"),
        self_transfer_hubs=(),
        best_months=(3, 4, 5, 10, 11),
        vibe_tags=("petra", "col", "macera"),
        student_tip="Jordan Pass alırsan Petra + Wadi Rum girişleri dahil olur; Pegasus SAW-AMM gece uçuşları çok ucuz.",
    ),
    Destination(
        code="SSH", alt_codes=("HRG", "CAI"), city="Şarm El Şeyh", country="Mısır", country_code="EG",
        region="ortadogu", distance_band="yakin", flight_hours_from_ist=2.6,
        visa_status_tr="kapida_vize", visa_note="Sina Yarımadası 15 gün ücretsiz / Mısır geneli kapıda 25$ vize",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=32, daily_food_transit_eur=13,
        car_rental_eur_per_day=25, typical_rt_flight_eur=120,
        cheap_airlines=("Pegasus", "AJet"),
        self_transfer_hubs=(),
        best_months=(10, 11, 12, 2, 3, 4),
        vibe_tags=("kisin-yaz", "dalis", "ucuz"),
        student_tip="Kışın tişörtle denize girmek için Türkiye'den en ucuz rota; sadece Sina (Şarm/Dahab) için vize ücretsiz!",
    ),
    Destination(
        code="CMN", alt_codes=("RAK",), city="Kazablanka / Marakeş", country="Fas", country_code="MA",
        region="ortadogu", distance_band="orta", flight_hours_from_ist=4.8,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=34, daily_food_transit_eur=16,
        car_rental_eur_per_day=22, typical_rt_flight_eur=210,
        cheap_airlines=("Pegasus", "Royal Air Maroc", "Air Arabia"),
        self_transfer_hubs=("SAW", "BCN", "MXP"),
        best_months=(3, 4, 5, 10, 11),
        vibe_tags=("kultur", "col", "riad", "macera"),
        student_tip="Air Arabia'nın SAW-Tanca/Kazablanka kampanyalarını takip et; Marakeş'te riad hosteller 10-14€.",
    ),

    # ==================== ORTA ASYA (VİZESİZ, ORTA MESAFE) ====================
    Destination(
        code="ALA", alt_codes=(), city="Almatı", country="Kazakistan", country_code="KZ",
        region="orta_asya", distance_band="orta", flight_hours_from_ist=5.2,
        visa_status_tr="vizesiz", visa_note="30 güne kadar vizesiz",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=35, daily_food_transit_eur=16,
        car_rental_eur_per_day=32, typical_rt_flight_eur=230,
        cheap_airlines=("Pegasus", "Air Astana", "SCAT"),
        self_transfer_hubs=(),
        best_months=(5, 6, 7, 8, 9),
        vibe_tags=("doga", "dag", "gol", "asya-kapisi"),
        student_tip="Hem doğa harikası hem de Doğu Asya/Japonya'ya ucuz aktarma kapısı olarak kullanılabilir!",
    ),
    Destination(
        code="TAS", alt_codes=(), city="Taşkent", country="Özbekistan", country_code="UZ",
        region="orta_asya", distance_band="orta", flight_hours_from_ist=4.7,
        visa_status_tr="vizesiz", visa_note="30 güne kadar vizesiz",
        hostel_eur_per_night=11, budget_hotel_eur_per_night=32, daily_food_transit_eur=13,
        car_rental_eur_per_day=30, typical_rt_flight_eur=240,
        cheap_airlines=("Uzbekistan Airways", "Centrum Air", "Qanot Sharq", "THY"),
        self_transfer_hubs=(),
        best_months=(4, 5, 9, 10),
        vibe_tags=("ipek-yolu", "tarih", "ucuz"),
        student_tip="Semerkant ve Buhara'ya hızlı trenle geç; yemek ve hostel aşırı ekonomik.",
    ),

    # ==================== JAPONYA & GÜNEY KORE (VİZESİZ, UZAK DOĞU HACK!) ====================
    Destination(
        code="TYO", alt_codes=("NRT", "HND"), city="Tokyo", country="Japonya", country_code="JP",
        region="japonya_kore", distance_band="uzak", flight_hours_from_ist=11.5,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz (Bordo pasaport)",
        hostel_eur_per_night=24, budget_hotel_eur_per_night=55, daily_food_transit_eur=28,
        car_rental_eur_per_day=45, typical_rt_flight_eur=480,
        cheap_airlines=("China Southern", "Air China", "China Eastern", "Sichuan Airlines", "Qatar Airways", "Etihad"),
        self_transfer_hubs=("CAN", "PEK", "PVG", "BKK", "KUL", "SIN", "DXB", "AUH"),
        best_months=(3, 4, 5, 10, 11),
        vibe_tags=("japonya", "anime", "teknoloji", "yemek", "vizesiz"),
        student_tip="JAPONYA HACK: Direkt THY yerine China Southern (Guangzhou) / Air China (Pekin) / Sichuan (Chengdu) aktarmalı uçuşlar 420-520€ bandında! Kapsül otel + 7-Eleven/Matsuya yemekle günlük 50€'ya Tokyo yapılır.",
    ),
    Destination(
        code="KIX", alt_codes=("OSA",), city="Osaka / Kyoto", country="Japonya", country_code="JP",
        region="japonya_kore", distance_band="uzak", flight_hours_from_ist=11.2,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=20, budget_hotel_eur_per_night=48, daily_food_transit_eur=25,
        car_rental_eur_per_day=42, typical_rt_flight_eur=460,
        cheap_airlines=("China Southern", "Air China", "China Eastern", "Sichuan Airlines", "Scoot"),
        self_transfer_hubs=("PVG", "PEK", "CAN", "KUL", "BKK", "SIN"),
        best_months=(3, 4, 5, 10, 11),
        vibe_tags=("japonya", "kyoto", "kultur", "yemek"),
        student_tip="Osaka (KIX) uçuşları genelde Tokyo'dan 40-80€ daha ucuzdur! Kyoto ve Nara'ya 45 dk yerel trenle geçebilirsin.",
    ),
    Destination(
        code="ICN", alt_codes=(), city="Seul", country="Güney Kore", country_code="KR",
        region="japonya_kore", distance_band="uzak", flight_hours_from_ist=10.3,
        visa_status_tr="k_eta", visa_note="90 güne kadar vizesiz (online K-ETA izni gerekir, ~10$)",
        hostel_eur_per_night=18, budget_hotel_eur_per_night=45, daily_food_transit_eur=22,
        car_rental_eur_per_day=40, typical_rt_flight_eur=470,
        cheap_airlines=("China Southern", "Air China", "Asiana", "MIAT Mongolian", "Uzbekistan Airways"),
        self_transfer_hubs=("PEK", "PVG", "TAS", "ALA", "ULN"),
        best_months=(4, 5, 9, 10),
        vibe_tags=("kore", "kpop", "yemek", "gece-hayati"),
        student_tip="Seul-Osaka arası Jeju Air/Peach/T'way ile 55€! Tek uzun uçuşla Kore + Japonya kombosu yapabilirsin.",
    ),

    # ==================== GÜNEYDOĞU ASYA (VİZESİZ, ÖĞRENCİ CENNETİ) ====================
    Destination(
        code="BKK", alt_codes=("DMK",), city="Bangkok", country="Tayland", country_code="TH",
        region="asya", distance_band="uzak", flight_hours_from_ist=9.5,
        visa_status_tr="vizesiz", visa_note="30-60 güne kadar vizesiz",
        hostel_eur_per_night=9, budget_hotel_eur_per_night=24, daily_food_transit_eur=14,
        car_rental_eur_per_day=24, typical_rt_flight_eur=430,
        cheap_airlines=("Oman Air", "Gulf Air", "Air Arabia", "Etihad", "China Southern", "IndiGo"),
        self_transfer_hubs=("SHJ", "AUH", "DXB", "MCT", "BAH", "DEL"),
        best_months=(11, 12, 1, 2, 3),
        vibe_tags=("tropikal", "en-ucuz-konaklama", "sokak-lezzeti", "asya-hub"),
        student_tip="Air Arabia (SAW -> Sharjah -> BKK) veya IndiGo ile 380-450€'ya inebiliyor; 8€'ya havuzlu hostel ve 2€'ya Pad Thai!",
    ),
    Destination(
        code="KUL", alt_codes=(), city="Kuala Lumpur", country="Malezya", country_code="MY",
        region="asya", distance_band="uzak", flight_hours_from_ist=10.4,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz (MDAC online form)",
        hostel_eur_per_night=10, budget_hotel_eur_per_night=26, daily_food_transit_eur=14,
        car_rental_eur_per_day=22, typical_rt_flight_eur=440,
        cheap_airlines=("Air Arabia", "Oman Air", "Qatar Airways", "Etihad", "Batik Air"),
        self_transfer_hubs=("SHJ", "DXB", "AUH", "DOH", "MCT"),
        best_months=(1, 2, 3, 6, 7, 8),
        vibe_tags=("asya-hub", "ucuz", "modern", "tropikal"),
        student_tip="AirAsia'nın ana merkezi! Kuala Lumpur'a ucuza uçup oradan Bali, Singapur, Tayland veya Japonya'ya 40-100€'ya zıplayabilirsin.",
    ),
    Destination(
        code="DPS", alt_codes=(), city="Bali (Denpasar)", country="Endonezya", country_code="ID",
        region="asya", distance_band="uzak", flight_hours_from_ist=13.0,
        visa_status_tr="kapida_vize", visa_note="30 gün kapıda vize (VoA ~32$)",
        hostel_eur_per_night=10, budget_hotel_eur_per_night=26, daily_food_transit_eur=15,
        car_rental_eur_per_day=25, typical_rt_flight_eur=520,
        cheap_airlines=("Qatar Airways", "Etihad", "Scoot", "AirAsia (KUL aktarmalı)"),
        self_transfer_hubs=("KUL", "SIN", "BKK", "DXB"),
        best_months=(4, 5, 6, 7, 8, 9, 10),
        vibe_tags=("tropikal", "sorf", "doga", "dijital-gocebe"),
        student_tip="IST -> KUL ayrı bilet + KUL -> DPS AirAsia (~45€) bölünmüş bilet hackiyle 100-150€ tasarruf edebilirsin.",
    ),
    Destination(
        code="SIN", alt_codes=(), city="Singapur", country="Singapur", country_code="SG",
        region="asya", distance_band="uzak", flight_hours_from_ist=10.6,
        visa_status_tr="vizesiz", visa_note="30 güne kadar vizesiz",
        hostel_eur_per_night=24, budget_hotel_eur_per_night=70, daily_food_transit_eur=22,
        car_rental_eur_per_day=55, typical_rt_flight_eur=460,
        cheap_airlines=("Scoot", "Qatar Airways", "Etihad", "Gulf Air"),
        self_transfer_hubs=("ATH", "DXB", "KUL"),
        best_months=(2, 3, 4, 7, 8),
        vibe_tags=("futuristik", "yemek", "asya-hub"),
        student_tip="Atina (ATH) çıkışlı Scoot uçuşları çok ucuz! Hawker center'larda 4€'ya Michelin ödüllü yemek yiyebilirsin.",
    ),
    Destination(
        code="MNL", alt_codes=("CEB",), city="Manila / Cebu", country="Filipinler", country_code="PH",
        region="asya", distance_band="uzak", flight_hours_from_ist=11.8,
        visa_status_tr="vizesiz", visa_note="30 güne kadar vizesiz",
        hostel_eur_per_night=11, budget_hotel_eur_per_night=28, daily_food_transit_eur=15,
        car_rental_eur_per_day=28, typical_rt_flight_eur=490,
        cheap_airlines=("Gulf Air", "Kuwait Airways", "Oman Air", "Etihad"),
        self_transfer_hubs=("DXB", "KUL", "SIN"),
        best_months=(12, 1, 2, 3, 4, 5),
        vibe_tags=("adalar", "dalis", "tropikal"),
        student_tip="Cebu Pacific ile adalar arası 25€'ya uçulur; Palawan ve Siargao öğrenci cenneti.",
    ),
    Destination(
        code="MLE", alt_codes=(), city="Maldivler (Maafushi)", country="Maldivler", country_code="MV",
        region="asya", distance_band="uzak", flight_hours_from_ist=8.2,
        visa_status_tr="kapida_ucretsiz", visa_note="30 güne kadar kapıda ücretsiz vize",
        hostel_eur_per_night=28, budget_hotel_eur_per_night=48, daily_food_transit_eur=22,
        car_rental_eur_per_day=0, typical_rt_flight_eur=410,
        cheap_airlines=("Air Arabia", "Wizz Air Abu Dhabi", "Gulf Air", "Flydubai"),
        self_transfer_hubs=("AUH", "SHJ", "DXB"),
        best_months=(11, 12, 1, 2, 3, 4),
        vibe_tags=("plaj", "tropikal", "yerel-ada"),
        student_tip="Lüks resort yerine yerel ada (Maafushi / Thulusdhoo) pansiyonları 30€! SAW -> AUH -> MLE Wizz Air/Air Arabia kombosu efsane ucuz.",
    ),

    # ==================== GÜNEY AMERİKA (VİZESİZ, UZAK) ====================
    Destination(
        code="GRU", alt_codes=("GIG",), city="São Paulo / Rio", country="Brezilya", country_code="BR",
        region="guney_amerika", distance_band="uzak", flight_hours_from_ist=13.5,
        visa_status_tr="vizesiz", visa_note="90 güne kadar vizesiz",
        hostel_eur_per_night=14, budget_hotel_eur_per_night=38, daily_food_transit_eur=18,
        car_rental_eur_per_day=25, typical_rt_flight_eur=650,
        cheap_airlines=("Iberia", "TAP", "Ethiopian Airlines", "Royal Air Maroc"),
        self_transfer_hubs=("CMN", "ADD", "MAD"),
        best_months=(3, 4, 5, 9, 10, 11),
        vibe_tags=("plaj", "kultur", "macera"),
        student_tip="Royal Air Maroc (Kazablanka) veya Ethiopian (Addis Ababa) aktarmalı biletler Avrupa aktarmasız vizesiz gider!",
    ),

    # ==================== YURT İÇİ (TÜRKİYE) ====================
    Destination(
        code="AYT", alt_codes=(), city="Antalya (Olimpos / Kaş)", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.2,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş (Vize gerekmez)",
        hostel_eur_per_night=14, budget_hotel_eur_per_night=32, daily_food_transit_eur=12,
        car_rental_eur_per_day=22, typical_rt_flight_eur=55,
        cheap_airlines=("Pegasus", "AJet", "SunExpress"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("deniz", "kamp", "bungalov", "yurtici"),
        student_tip="Olimpos ağaç evleri ve Kaş pansiyonları Mayıs-Haziran ve Eylül-Ekim'de yarı fiyatına düşer.",
    ),
    Destination(
        code="ADB", alt_codes=(), city="İzmir (Çeşme / Urla / Foça)", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.1,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş",
        hostel_eur_per_night=14, budget_hotel_eur_per_night=32, daily_food_transit_eur=12,
        car_rental_eur_per_day=22, typical_rt_flight_eur=50,
        cheap_airlines=("Pegasus", "AJet", "SunExpress"),
        self_transfer_hubs=(),
        best_months=(4, 5, 6, 9, 10),
        vibe_tags=("ege", "deniz", "hafta-sonu", "yurtici"),
        student_tip="İZBAN + ESHOT ile havalimanından merkeze ve Urla/Foça'ya çok ucuza geçebilirsin.",
    ),
    Destination(
        code="DLM", alt_codes=("BJV",), city="Fethiye / Marmaris (Dalaman)", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.2,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş",
        hostel_eur_per_night=15, budget_hotel_eur_per_night=35, daily_food_transit_eur=13,
        car_rental_eur_per_day=24, typical_rt_flight_eur=58,
        cheap_airlines=("Pegasus", "AJet"),
        self_transfer_hubs=(),
        best_months=(5, 6, 9, 10),
        vibe_tags=("deniz", "doga", "likya", "yurtici"),
        student_tip="Kabak Koyu / Kelebekler Vadisi kamp + pansiyon öğrenci bütçesinin favorisi.",
    ),
    Destination(
        code="ASR", alt_codes=("NAV",), city="Kapadokya (Kayseri / Nevşehir)", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.3,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş",
        hostel_eur_per_night=13, budget_hotel_eur_per_night=34, daily_food_transit_eur=11,
        car_rental_eur_per_day=22, typical_rt_flight_eur=52,
        cheap_airlines=("Pegasus", "AJet", "THY"),
        self_transfer_hubs=(),
        best_months=(4, 5, 9, 10, 11),
        vibe_tags=("kultur", "balon", "hafta-sonu", "yurtici"),
        student_tip="Göreme'de mağara hostellerde 12-15€'ya kalıp gün doğumunu terastan ücretsiz izleyebilirsin.",
    ),
    Destination(
        code="TZX", alt_codes=("RZV",), city="Trabzon / Karadeniz Yaylaları", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.6,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=28, daily_food_transit_eur=11,
        car_rental_eur_per_day=23, typical_rt_flight_eur=54,
        cheap_airlines=("Pegasus", "AJet", "THY"),
        self_transfer_hubs=(),
        best_months=(6, 7, 8, 9),
        vibe_tags=("doga", "yayla", "roadtrip", "yurtici"),
        student_tip="3-4 kişi araç kiralayıp Uzungöl-Ayder-Pokut rotası yapmak kişi başı çok ucuza gelir.",
    ),
    Destination(
        code="GZT", alt_codes=(), city="Gaziantep (Gastronomi)", country="Türkiye", country_code="TR",
        region="yurtici", distance_band="yurtici", flight_hours_from_ist=1.6,
        visa_status_tr="yurtici", visa_note="Yurt içi uçuş",
        hostel_eur_per_night=12, budget_hotel_eur_per_night=26, daily_food_transit_eur=13,
        car_rental_eur_per_day=21, typical_rt_flight_eur=50,
        cheap_airlines=("Pegasus", "AJet", "SunExpress"),
        self_transfer_hubs=(),
        best_months=(3, 4, 5, 10, 11),
        vibe_tags=("yemek", "tarih", "hafta-sonu", "yurtici"),
        student_tip="Hafta sonu 2 günlük gastronomi kaçamağı için Türkiye'nin en fiyat/performans rotası.",
    ),
]


REGION_LABELS: dict[str, str] = {
    "all": "Tümü (Yurt İçi + Vizesiz Yurt Dışı)",
    "vizesiz": "Tüm Vizesiz Yurt Dışı",
    "yurtici": "Yurt İçi (Türkiye)",
    "balkanlar": "Balkanlar (Yakın, 1-2 saat)",
    "kafkasya": "Kafkasya (Kimlikle Vizesiz, 2-3 saat)",
    "ortadogu": "Orta Doğu & Kuzey Afrika",
    "orta_asya": "Orta Asya (4-5 saat)",
    "japonya_kore": "Japonya & Güney Kore (Uzak Doğu)",
    "asya": "Güneydoğu Asya & Maldivler",
    "guney_amerika": "Güney Amerika",
}

DISTANCE_LABELS: dict[str, str] = {
    "all": "Tüm Mesafeler",
    "yurtici": "Yurt İçi",
    "yakin": "Yakın (1-3 saat — Balkanlar, Kafkasya, Orta Doğu)",
    "orta": "Orta Mesafe (3-6 saat — Orta Asya, Fas)",
    "uzak": "Uzak Mesafe (7+ saat — Japonya, Asya, Güney Amerika)",
}


def filter_destinations(
    region: str = "all",
    distance: str = "all",
    visa_free_only: bool = False,
    query: str = "",
) -> list[Destination]:
    results = list(DESTINATIONS)
    if region and region != "all":
        if region == "vizesiz":
            results = [d for d in results if d.region != "yurtici"]
        elif region == "japonya":
            results = [d for d in results if d.country_code == "JP"]
        elif region == "asya_all":
            results = [d for d in results if d.region in ("asya", "japonya_kore", "orta_asya")]
        else:
            results = [d for d in results if d.region == region]
    if distance and distance != "all":
        results = [d for d in results if d.distance_band == distance]
    if visa_free_only:
        results = [d for d in results if d.visa_status_tr in ("vizesiz", "kimlikle", "kapida_ucretsiz", "k_eta")]
    if query:
        q = query.lower().strip()
        results = [
            d for d in results
            if q in d.city.lower()
            or q in d.country.lower()
            or q in d.code.lower()
            or any(q in t for t in d.vibe_tags)
        ]
    return results


def find_destination_by_code(code: str) -> Destination | None:
    c = code.upper().strip()
    for d in DESTINATIONS:
        if d.code == c or c in d.alt_codes:
            return d
    return None
