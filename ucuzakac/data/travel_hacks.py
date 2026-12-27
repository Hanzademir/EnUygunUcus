"""Türkiye ve global öğrenci seyahat hackleri, kampanya siteleri ve topluluk rehberi."""

from __future__ import annotations

from typing import Any

TRAVEL_HACKS: list[dict[str, Any]] = [
    {
        "id": "ist-saw-dual",
        "category": "ucus",
        "title": "IST vs SAW Çift Havalimanı Hacki",
        "summary": "İstanbul'da sadece IST aramak en büyük hata. Pegasus ve AJet'in Balkanlar, Kafkasya, Orta Doğu ve yurt içi kampanyalarının %80'i Sabiha Gökçen (SAW) çıkışlıdır.",
        "savings": "%25 - %55 tasarruf",
    },
    {
        "id": "japan-china-layover",
        "category": "japonya-asya",
        "title": "Japonya & Kore'ye Çin/Körfez Aktarma Hacki",
        "summary": "Direkt THY yerine China Southern (CAN), Air China (PEK), China Eastern (PVG) veya Sichuan Airlines (TFU) aktarmalı uçuşlar gidiş-dönüş 420-520€ bandına iner. 8-18 saatlik aktarmada Çin transit vizesiz/kolay stopover fırsatı sunar.",
        "savings": "12.000 - 20.000 TL tasarruf",
    },
    {
        "id": "self-transfer-asia",
        "category": "japonya-asya",
        "title": "Bölünmüş Bilet (Self-Transfer) Asya Hacki",
        "summary": "SAW -> Abu Dabi/Sharjah/Dubai (Air Arabia/Wizz Air) + oradan Kuala Lumpur/Bangkok/Maldivler, ya da Kuala Lumpur'dan AirAsia ile Japonya/Bali'ye ayrı bilet almak (Kiwi.com Nomad mantığı) tek biletten çok daha ucuz olabilir. Aktarmada en az 5-6 saat pay bırak!",
        "savings": "%20 - %40 tasarruf",
    },
    {
        "id": "osaka-instead-tokyo",
        "category": "japonya-asya",
        "title": "Tokyo Yerine Osaka (KIX) veya Seul (ICN) İniş Hacki",
        "summary": "Japonya'ya uçarken sadece NRT/HND değil KIX (Osaka) ve ICN (Seul) fiyatlarına da bak. Seul-Osaka arası düşük bütçeli (Jeju Air, Peach, T'way) uçuşlar 50-65€!",
        "savings": "3.000 - 7.000 TL tasarruf",
    },
    {
        "id": "student-clubs",
        "category": "ogrenci",
        "title": "Öğrenci Kulüpleri & ISIC Kart İndirimi",
        "summary": "THY Miles&Smiles Öğrenci (ekstra bagaj + %10-20 indirim), Qatar Airways Student Club (ücretsiz Wi-Fi + ekstra bagaj + 3. uçuşta %20 indirim) ve ISIC Kart ile öğrenci tarifelerini mutlaka aktif et.",
        "savings": "%10 - %20 + ücretsiz bagaj",
    },
    {
        "id": "bridge-holidays",
        "category": "takvim",
        "title": "Resmi Tatil İzin Birleştirme & 45-60 Gün Önce Kuralı",
        "summary": "23 Nisan, 19 Mayıs, 15 Temmuz, 30 Ağustos, 29 Ekim ve Bayram tatillerinde 1-2 gün izin ekleyerek 4-9 günlük tatil çıkar. Biletleri tatilden 45-75 gün önce, Salı-Çarşamba çıkışlı ara.",
        "savings": "%30 - %50 tasarruf",
    },
    {
        "id": "error-fare-rules",
        "category": "kampanya",
        "title": "Hatalı Fiyat (Error Fare) Altın Kuralları",
        "summary": "Secret Flying veya Travel-Dealz'de hatalı ucuz bilet gördüğünde: 1) Hemen al, bekleme. 2) Havayolunu ASLA arayıp 'bu fiyat gerçek mi?' diye sorma! 3) Otel/hostel rezervasyonunu bilet kesinleşene kadar (1-2 hafta) ücretsiz iptalli yap.",
        "savings": "%60 - %85 tasarruf",
    },
    {
        "id": "hostel-agoda-hack",
        "category": "konaklama",
        "title": "Asya'da Agoda, Avrupa/Balkanlar'da Hostelworld & Booking Mobil Hacki",
        "summary": "Japonya, Tayland, Malezya ve Bali'de Agoda mobil uygulaması Booking'den %15-25 daha ucuzdur. Japonya'da temiz kapsül oteller ve business oteller (Toyoko Inn, APA, Nine Hours) öğrenci bütçesi dostudur.",
        "savings": "%15 - %30 tasarruf",
    },
    {
        "id": "batumi-border-hack",
        "category": "yakin",
        "title": "Rize/Trabzon İç Hat + Sarp Yürüyerek Batum Hacki",
        "summary": "Direkt yurt dışı vergili Batum uçuşu yerine Rize-Artvin (RZV) iç hat bileti alıp Havaş ile 45 dakikada Sarp sınır kapısından kimlikle Gürcistan'a geçebilirsin.",
        "savings": "%40 - %60 tasarruf",
    },
]

DEAL_SOURCES: list[dict[str, str]] = [
    {"name": "Ucuza Uçak (TR)", "url": "https://ucuzaucak.net/", "type": "kampanya-tr", "desc": "Türkiye çıkışlı mil, Pegasus/AJet/THY indirim ve seyahat fırsatları"},
    {"name": "Enuygun Kampanyalar", "url": "https://www.enuygun.com/kampanyalar/", "type": "kampanya-tr", "desc": "Türkiye banka, taksit ve uçak/otel/araç kampanyaları"},
    {"name": "Ucuzabilet Kampanyalar", "url": "https://www.ucuzabilet.com/kampanyalar", "type": "kampanya-tr", "desc": "ETS Tur güvencesiyle dönemsel uçuş indirimleri"},
    {"name": "Pegasus Kampanyalar", "url": "https://www.flypgs.com/kampanyalar", "type": "havayolu", "desc": "9€ + vergi yurt dışı ve 499 TL yurt içi flash kampanyaları"},
    {"name": "AJet Kampanyalar", "url": "https://ajet.com/tr/kampanyalar", "type": "havayolu", "desc": "SAW ve ESB çıkışlı Balkanlar, Kafkasya ve Avrupa indirimleri"},
    {"name": "Turna.com", "url": "https://www.turna.com/", "type": "ucus-tr", "desc": "Akıllı Uçuş (farklı havayollarını birleştiren ucuz aktarma) ve puan sistemi"},
    {"name": "Obilet", "url": "https://www.obilet.com/", "type": "ucus-tr", "desc": "Uçak + otobüs + otel + araç kiralama kombine kampanyalar"},
    {"name": "Secret Flying", "url": "https://www.secretflying.com/euro-deals/", "type": "error-fare", "desc": "Dünya çapında hatalı fiyatlı (error fare) uçak biletleri"},
    {"name": "Travel-Dealz", "url": "https://travel-dealz.com/", "type": "error-fare", "desc": "Avrupa & İstanbul çıkışlı ucuz uzun mesafe (Japonya/Asya/ABD) fırsatları"},
    {"name": "Kiwi.com Nomad", "url": "https://www.kiwi.com/en/nomad/", "type": "hack-motoru", "desc": "Kendi kendine aktarma (self-transfer) ve çoklu şehir en ucuz rota motoru"},
    {"name": "Skiplagged", "url": "https://skiplagged.com/", "type": "hack-motoru", "desc": "Hidden-city (gizli şehir) uçuş bileti arama motoru (sadece kabin bagajıyla)"},
    {"name": "Hostelworld", "url": "https://www.hostelworld.com/", "type": "konaklama", "desc": "Öğrenci bütçesi dostu sosyal hosteller ve kapsül oteller"},
    {"name": "Agoda", "url": "https://www.agoda.com/", "type": "konaklama", "desc": "Japonya ve Güneydoğu Asya'da en düşük otel/hostel fiyatları"},
    {"name": "Otelz / Tatilsepeti", "url": "https://www.otelz.com/", "type": "konaklama-tr", "desc": "Yurt içi ön ödemesiz pansiyon ve ekonomik oteller"},
    {"name": "Yolcu360", "url": "https://yolcu360.com/", "type": "arac", "desc": "Türkiye ve yurt dışı karşılaştırmalı ucuz araç kiralama"},
    {"name": "DiscoverCars", "url": "https://www.discovercars.com/", "type": "arac", "desc": "Balkanlar, Avrupa ve Asya'da en ucuz yerel araç kiralama karşılaştırması"},
]
