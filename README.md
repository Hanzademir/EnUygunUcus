<div align="center">

<img src="assets/logo.png" alt="UcuzaKaç Logo" width="128" height="128" />

# UcuzaKaç ✈️🎒

**Türkiye tabanlı, öğrenci bütçesi dostu ucuz uçuş, hostel/pansiyon/otel, araç kiralama, vizesiz rota planlayıcı, kampanya radarı, MCP sunucusu ve Windows masaüstü pop-up uygulaması.**

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![MCP Ready](https://img.shields.io/badge/MCP-FastMCP_Server-06B6D4)](mcp.json)
[![API Key Free](https://img.shields.io/badge/API_Anahtarı-Gerekmez-10B981)](#hızlı-kurulum-3-adım)
[![License: MIT](https://img.shields.io/badge/License-MIT-F97316)](LICENSE)

<br />

<img src="assets/demo.gif" alt="UcuzaKaç Tanıtım Önizlemesi" width="100%" />

> 🎬 **HD Tanıtım Videosu (MP4):** [`assets/demo.mp4`](assets/demo.mp4)

</div>

---

## 🌟 Neden UcuzaKaç?

Öğrenci bütçesiyle seyahat etmek isteyenler için **sıfır API anahtarı** ile kutudan çıktığı gibi çalışır:

- **✈️ Canlı Uçuş Arama (IST + SAW Paralel):** Google Flights üzerinden anlık fiyat çeker; İstanbul gibi çift havalimanlı şehirlerde hem `IST` hem `SAW`'ı aynı anda tarar. Aktarmalı uçuşlar daha ucuzsa öğrenci modunda en üstte listeler.
- **🛂 2026 Vizesiz Destinasyonlar & Uzaklık Filtresi:** Yurt İçi, Balkanlar, Sadece TC Kimlikle Kafkasya (Gürcistan/Azerbaycan), Orta Doğu, Orta Asya, **Japonya & Güney Kore**, Güneydoğu Asya ve Güney Amerika rotaları — uzaklık ve bölgeye göre filtrelenir.
- **🇯🇵 Asya & Japonya Aktarma / Self-Transfer Hackleri:** Çin (China Southern / Air China / Sichuan) ve Körfez (Air Arabia / Qatar / Etihad) aktarma taktikleri, Osaka (`KIX`) / Seul (`ICN`) giriş hackleri + **Enuygun, Ucuzabilet, Turna (Akıllı Uçuş), Kiwi.com, Skyscanner ve Skiplagged** tek tıkla arama linkleri.
- **🏨 Hostel, Pansiyon, Ekonomik Otel & Araç Kiralama:** Gecelik hostel/pansiyon ve araç kiralama (4 arkadaş bölüşünce kişi başı dahil!) bütçesini hesaplar; **Agoda (Asya/Japonya'da en ucuz), Hostelworld, Booking, Otelz, Tatilsepeti, Enuygun, Yolcu360 ve DiscoverCars** hazır linklerini sunar.
- **🔥 Canlı Kampanya & Hatalı Bilet (Error Fare) Radarı:** `ucuzaucak.net`, `travel-dealz.com` ve `secretflying.com` RSS akışlarını anlık tarar; Pegasus, AJet, THY ve Enuygun kampanya merkezlerini tek yerde toplar.
- **📅 Ülkeye Göre Resmi Tatil & İzin Birleştirme Takvimi:** Türkiye (varsayılan) veya seçtiğin **herhangi bir ülkenin** (`TR`, `DE`, `GB`, `US`...) resmi tatillerini çeker, *"Pazartesi 1 gün izinle 4 gün tatil!"* analizini yapar ve tatilden **1-2 ay önce** erken rezervasyon penceresini bildirir.
- **📧 Konseptli HTML E-posta Bülteni:** Haftalık, aylık veya yaklaşan tatile özel şık HTML seyahat bülteni oluşturup istediğin e-posta adresine (Gmail Uygulama Şifresi / SMTP ile) otomatik yollar.
- **🤖 MCP Sunucusu + 🖥️ Windows Sistem Tepsisi & Mini Pop-up Radar:** İster Antigravity / Claude Desktop / Cursor / VS Code içinden doğal dille kullan, ister Windows sağ alt sistem tepsisine sabitleyip köşede açılan **Mini Pop-up Radarı** ile kafana estiğinde tek tıkla fırsatlara bak!

---

## ⚡ Hızlı Kurulum (3 Adım)

> Gereksinim: Sadece [`uv`](https://docs.astral.sh/uv/) (Python otomatik kurulur, ek ayar gerekmez).

```bash
# 1. Projeyi indir
git clone https://github.com/Hanzademir/EnUygunUcus.git
cd EnUygunUcus

# 2. Bağımlılıkları tek komutla kur
uv sync

# 3. Masaüstü Uygulamasını (Sistem Tepsisi + Mini Pop-up Radar) başlat!
uv run ucuzakac-desktop
```

> 💡 **Windows 1-Tıkla Başlatma:** `scripts/start_tray.bat` dosyasına çift tıklayabilirsin. Bilgisayar açıldığında otomatik sessizce başlaması için `scripts/install_startup.ps1` dosyasını çalıştırman yeterli!

---

## 🖥️ Nasıl Kullanılır? (3 Farklı Yol)

### 1️⃣ Google Chrome / Edge Tarayıcı Eklentisi (Önerilen!)

`extension/` klasörü, sıfır kurulumla çalışan **Manifest V3 Chrome/Edge eklentisidir** (canlı döviz kuru, Tur vs Bireysel karşılaştırma, vizesiz öğrenci paketleri, canlı RSS kampanyalar ve tatil takvimi doğrudan eklenti içinde çalışır):

1. Google Chrome'da adres çubuğuna `chrome://extensions` yaz (Edge için `edge://extensions`).
2. Sağ üstten **Geliştirici Modu (Developer mode)** anahtarını aç.
3. **Paketlenmemiş öğe yükle (Load unpacked)** butonuna tıkla ve bu repodaki `extension/` klasörünü seç.
4. Eklentiyi araç çubuğuna sabitle (📌) — tek tıkla her an aç!

### 2️⃣ Masaüstü Uygulaması + Sistem Tepsisi & Mini Pop-up
```bash
uv run ucuzakac-desktop
```
- Sağ alt sistem tepsisinde **UcuzaKaç** ikonu belirir.
- İkona tıklayarak **🎯 Mini Pop-up Radarı** (köşede açılan kompakt pencere: *"🎲 Bana Rastgele Ucuz Kaçış Bul!"*, sıradaki tatil geri sayımı, canlı kampanyalar) veya **✈️ Tam Masaüstü Paneli**ni açabilirsin.
- Sadece tarayıcıda web paneli açmak istersen: `uv run ucuzakac web` → `http://127.0.0.1:8765`

### 2️⃣ AI Asistanlarda MCP Sunucusu Olarak Kullan (Antigravity, Claude Desktop, Cursor, VS Code)

MCP yapılandırma dosyana (`mcp_config.json` / `claude_desktop_config.json`) aşağıdaki bloğu ekle (`mcp.json` içinde de hazırdır):

```json
{
  "mcpServers": {
    "ucuzakac": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "C:/PROJE/YOLUN/EnUygunUcus",
        "ucuzakac-mcp"
      ]
    }
  }
}
```

Artık yapay zekana şunları sorabilirsin:
- *"Bana 20.000 TL altı 5 günlük vizesiz Balkanlar veya Kafkasya paketi planla (uçak + hostel + yemek)."*
- *"İstanbul'dan Tokyo veya Osaka'ya 2 ay sonrası için en ucuz aktarmalı uçuşları tara."*
- *"Türkiye'deki sıradaki resmi tatil ne zaman? İzin birleştirip gidebileceğim en ucuz 3 rotayı çıkar."*
- *"Şu an aktif hatalı bilet (error fare) veya Pegasus/AJet kampanyası var mı?"*
- *"Benim profilimi Ankara (ESB) olarak güncelle ve bu hafta için konseptli seyahat bültenini mail at."*

### 3️⃣ Komut Satırından (CLI) Hızlı Kullanım

```bash
uv run ucuzakac plan --region japonya_kore --days 8    # Japonya & Kore 8 günlük öğrenci paketi
uv run ucuzakac plan --region balkanlar --days 4       # Vizesiz Balkanlar 4 günlük paket
uv run ucuzakac flight NRT                             # IST + SAW'dan Tokyo canlı uçuş taraması
uv run ucuzakac deals                                  # Canlı kampanya & error fare radarı
uv run ucuzakac holidays                               # Yaklaşan tatiller & izin birleştirme
uv run ucuzakac mail --dry-run                         # Konseptli HTML bülten önizlemesi üret
uv run ucuzakac setup --city Ankara --country TR       # Şehir & ülke takvimi ayarla
```

---

## 📧 Otomatik Konsept E-posta Bülteni Kurulumu

1. `.env.example` dosyasını `.env` olarak kopyala (veya masaüstü uygulamasında **⚙️ Lokasyon & Ayarlar** sekmesini kullan).
2. Gmail kullanıyorsan Google Hesabında **2 Adımlı Doğrulama**'yı aç ve **Uygulama Şifreleri (App Passwords)** bölümünden 16 haneli şifre oluştur.
3. `SMTP_USER`, `SMTP_PASSWORD` ve `DIGEST_RECIPIENT_EMAIL` alanlarını doldur.
4. `DIGEST_SCHEDULE=weekly` (Pazartesi sabahı) veya `monthly` (Ayın 1'i) seçiliyse arka planda otomatik gönderilir!

---

## 🛠️ MCP Araç Listesi (16 Araç)

| Araç | Açıklama |
|---|---|
| `get_user_profile` / `configure_user_profile` | Şehir, havalimanı (`IST,SAW`), ülke takvimi (`TR`, `DE`...), bütçe ve mail ayarları |
| `list_visa_free_destinations` | 2026 Türkiye vizesiz & yurt içi destinasyonları bölge/uzaklık bazlı listeler |
| `search_cheap_flights` | Google Flights canlı arama + IST/SAW paralel tarama + TR/Global rezervasyon linkleri |
| `plan_student_trip_package` | Uçak + Hostel/Otel + Yemek/Ulaşım (+ Araç) toplam öğrenci paketi hesaplar |
| `search_stays_and_car_rentals` | Hostelworld, Agoda, Booking, Otelz, Enuygun, Yolcu360, DiscoverCars bütçe & linkleri |
| `scan_live_deals_and_campaigns` | Ucuza Uçak (TR), Travel-Dealz ve Secret Flying canlı RSS fırsat radarı |
| `get_upcoming_holidays_and_bridge_days` | Ülke resmi tatilleri, izin birleştirme tüyoları ve 1-2 ay önceden erken alım penceresi |
| `generate_random_concept_escape` | Yaklaşan tatile hizalı rastgele/konseptli öğrenci kaçış planı |
| `send_travel_digest_email` | Şık HTML konsept seyahat bülteni oluşturur, önizler ve SMTP ile gönderir |
| `track_flight_route` / `list_tracked_flight_routes` / `check_price_alerts_now` | SQLite fiyat geçmişi ve hedef TL fiyat alarmı |
| `get_travel_hacks_and_sources` | Japonya/Asya aktarma hackleri, öğrenci kulüpleri ve hata bileti kuralları |

---

## 💡 İlham Alınan Açık Kaynak Projeler

Bu proje; `affromero/flight-finder`, `flightclaw/agents`, `Abdulkadirbulbul/ucuza-bilet`, `TabasomJebreili/Cheap-Flight-Finder` ve `AWeirdDev/fast-flights` projelerindeki en iyi mimari fikirleri birleştirerek Türkiye ve öğrenci bütçesi odaklı sıfırdan geliştirilmiştir.

> 📝 **Not:** GitHub repo adını istersen GitHub Ayarları → *Repository name* kısmından `UcuzaKac` olarak güncelleyebilirsin; tüm kodlar ve paket adı `ucuzakac` olarak hazırdır.

---

<div align="center">
  MIT Lisansı ile açık kaynak geliştirilmiştir • İyi uçuşlar! ✈️
</div>
