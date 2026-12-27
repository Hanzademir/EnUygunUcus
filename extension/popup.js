// UcuzaKaç Chrome/Edge Eklentisi — Tam Bağımsız + Yerel Sunucu Destekli
let EUR_TRY = 42.5;

const DESTS = [
  { code: "SKP", city: "Üsküp", country: "Kuzey Makedonya", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 80, hostelEur: 11, foodEur: 13, tip: "Avrupa'nın en ucuz vizesiz başkenti; Ohrid Gölü'ne 3 saatte otobüsle geç!" },
  { code: "SJJ", city: "Saraybosna", country: "Bosna-Hersek", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 95, hostelEur: 13, foodEur: 15, tip: "SAW çıkışlı AJet/Pegasus çok ucuz; Mostar'a tren ~7€." },
  { code: "BEG", city: "Belgrad", country: "Sırbistan", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 100, hostelEur: 15, foodEur: 18, tip: "Hafta sonu kaçamağı için ideal; şehir içi otobüsler ücretsiz/çok ucuz." },
  { code: "TIA", city: "Tiran", country: "Arnavutluk", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 88, hostelEur: 12, foodEur: 15, tip: "4 arkadaş araç kiralayıp Arnavutluk Rivierası'nı çok ucuza gezebilirsin." },
  { code: "TBS", city: "Tiflis", country: "Gürcistan", region: "kafkasya", visa: "Sadece TC Kimlikle!", flightEur: 85, hostelEur: 10, foodEur: 14, tip: "Pasaport harcı yok! Metro ve yemek öğrenci bütçesinin favorisi." },
  { code: "GYD", city: "Bakü", country: "Azerbaycan", region: "kafkasya", visa: "Kimlikle / 90 gün", flightEur: 110, hostelEur: 11, foodEur: 15, tip: "AJet SAW/ESB çıkışlı kampanyaları 90€ bandına düşer." },
  { code: "KIX", city: "Osaka / Kyoto", country: "Japonya", region: "japonya", visa: "Vizesiz 90 gün", flightEur: 520, hostelEur: 20, foodEur: 25, tip: "Çin (China Southern/Air China) aktarmalı uçuşlar Tokyo'dan genelde daha ucuzdur! Agoda + kapsül otel kullan." },
  { code: "NRT", city: "Tokyo", country: "Japonya", region: "japonya", visa: "Vizesiz 90 gün", flightEur: 550, hostelEur: 24, foodEur: 28, tip: "Direkt THY yerine Pekin/Guangzhou/Chengdu aktarmalı bilet ara; 7-Eleven & Matsuya ile yemek 15-20€." },
  { code: "ICN", city: "Seul", country: "Güney Kore", region: "japonya", visa: "Vizesiz (K-ETA)", flightEur: 500, hostelEur: 18, foodEur: 22, tip: "Seul-Osaka arası Peach/Jeju Air 55€! Kore + Japonya kombosu yapılabilir." },
  { code: "BKK", city: "Bangkok", country: "Tayland", region: "asya", visa: "Vizesiz 60 gün", flightEur: 440, hostelEur: 9, foodEur: 14, tip: "Air Arabia (SAW->Sharjah->BKK) en ucuz aktarma; havuzlu hostel 9€!" },
  { code: "KUL", city: "Kuala Lumpur", country: "Malezya", region: "asya", visa: "Vizesiz 90 gün", flightEur: 450, hostelEur: 10, foodEur: 14, tip: "AirAsia merkezi: buradan Bali/Singapur/Japonya'ya 40-100€ zıplanır." },
  { code: "ASR", city: "Kapadokya", country: "Türkiye", region: "yurtici", visa: "Yurt İçi", flightEur: 50, hostelEur: 13, foodEur: 11, tip: "Göreme mağara hostelleri 12-15€, gün doğumu terastan ücretsiz." },
  { code: "AYT", city: "Antalya / Kaş", country: "Türkiye", region: "yurtici", visa: "Yurt İçi", flightEur: 55, hostelEur: 14, foodEur: 12, tip: "Olimpos bungalov ve Kaş pansiyonları bahar aylarında yarı fiyatına." }
];

const TOURS = {
  TYO: { title: "Japonya (8 Gün — Tokyo/Kyoto/Osaka)", days: 8, tourMinEur: 2450, tourMaxEur: 3450, diyFlightEur: 540, hostelEur: 22, foodEur: 26, extraEur: 130, tourUrl: "https://www.tatilsepeti.com/japonya-turlari", note: "Turlarda (Tatilsepeti/Jolly/ETS) öğle-akşam yemekleri ve tek kişi oda farkı (+500€) genelde hariçtir!" },
  BEG: { title: "Büyük Balkanlar (5 Gün — 3-5 Ülke)", days: 5, tourMinEur: 449, tourMaxEur: 779, diyFlightEur: 100, hostelEur: 14, foodEur: 16, extraEur: 35, tourUrl: "https://www.tatilsepeti.com/balkan-turlari", note: "Balkan turlarında ekstra tur paketleri (+150€) eklenince bireysel plan yarı fiyatına gelir." },
  SKP: { title: "Kısa Balkanlar (4 Gün — Üsküp/Ohrid)", days: 4, tourMinEur: 299, tourMaxEur: 489, diyFlightEur: 80, hostelEur: 11, foodEur: 13, extraEur: 25, tourUrl: "https://www.tatilsepeti.com/balkan-turlari", note: "SAW çıkışlı AJet/Pegasus bileti + Hostelworld ile 4 gün aşırı ekonomik." },
  TBS: { title: "Gürcistan (4 Gün — Tiflis Kimlikle)", days: 4, tourMinEur: 329, tourMaxEur: 499, diyFlightEur: 85, hostelEur: 10, foodEur: 14, extraEur: 20, tourUrl: "https://www.tatilsepeti.com/gurcistan-turlari", note: "Tiflis metro/yemek ucuz olduğu için bireysel gitmek hem özgür hem çok daha ucuz." },
  BKK: { title: "Tayland (7 Gün — Bangkok)", days: 7, tourMinEur: 1299, tourMaxEur: 1799, diyFlightEur: 440, hostelEur: 9, foodEur: 14, extraEur: 45, tourUrl: "https://www.tatilsepeti.com/tayland-turlari", note: "Tayland'da hostel 9€ + yemek 14€; bireysel plan tura göre %50+ tasarruf sağlar." }
};

function fmtTry(eur) {
  return Math.round(eur * EUR_TRY).toLocaleString("tr-TR") + " ₺";
}

function futureDate(days) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
}

// Tab switching
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
    if (btn.dataset.tab === "deals") loadDeals();
    if (btn.dataset.tab === "hol") loadHolidays();
  });
});

async function loadFx() {
  try {
    const r = await fetch("https://open.er-api.com/v6/latest/EUR");
    if (r.ok) {
      const j = await r.json();
      if (j.rates && j.rates.TRY) {
        EUR_TRY = j.rates.TRY;
        document.getElementById("fxLabel").textContent = `Canlı Kur: 1€ = ${EUR_TRY.toFixed(2)} ₺`;
      }
    }
  } catch (e) {}
  renderPackages();
  renderTourComparison();
}

function renderPackages(overrideList = null) {
  const region = document.getElementById("regionSel").value;
  const days = Math.max(2, Number(document.getElementById("daysInput").value) || 5);
  const nights = days - 1;
  const dep = futureDate(35);
  const ret = futureDate(35 + days);

  const list = overrideList || DESTS.filter((d) => d.region === region);
  const html = list.map((d) => {
    const flightTry = d.flightEur * EUR_TRY;
    const totalEur = d.flightEur + d.hostelEur * nights + d.foodEur * days;
    const overBudget = flightTry > 30000;
    const gfUrl = `https://www.google.com/travel/flights?q=Flights%20from%20IST%20to%20${d.code}%20on%20${dep}%20through%20${ret}&curr=TRY`;
    const kiwiUrl = `https://www.kiwi.com/tr/search/results/IST/${d.code}/${dep}/${ret}?sortBy=price`;
    const stayUrl = d.region === "japonya" || d.region === "asya"
      ? `https://www.agoda.com/search?city=${encodeURIComponent(d.city)}&checkIn=${dep}&checkOut=${ret}&sort=priceLowToHigh`
      : `https://www.hostelworld.com/st/hostels/?search_keywords=${encodeURIComponent(d.city)}&dateFrom=${dep}&dateTo=${ret}`;

    return `
      <div class="card">
        <div class="row">
          <strong style="font-size:14px;">✈️ ${d.city}, ${d.country}</strong>
          <span class="badge ${overBudget ? 'b-orange' : 'b-green'}">${d.visa}</span>
        </div>
        <div class="row" style="margin-top:5px;">
          <span class="price">${fmtTry(totalEur)}</span>
          <span class="small">${days} gün toplam (uçak + hostel + yemek)</span>
        </div>
        <div class="small" style="margin-top:4px;">
          Uçak: <strong>${fmtTry(d.flightEur)}</strong> • Hostel (${nights}g): <strong>${fmtTry(d.hostelEur * nights)}</strong>
        </div>
        ${overBudget ? `<div class="tip" style="border-color:#f97316;background:rgba(249,115,22,0.12);">⚠️ Uçak bileti 30.000 ₺ öğrenci eşiğine yakın/üzerinde! Daha ucuz alternatif için Balkanlar veya Tiflis'e göz at.</div>` : ""}
        <div class="tip">🎒 ${d.tip}</div>
        <div class="links">
          <a class="btn" href="${gfUrl}" target="_blank">Google Flights</a>
          <a class="btn btn-orange" href="${kiwiUrl}" target="_blank">Kiwi Aktarma</a>
          <a class="btn btn-ghost" href="${stayUrl}" target="_blank">Hostel/Otel</a>
        </div>
      </div>`;
  }).join("");
  document.getElementById("pkgList").innerHTML = html;
}

function renderTourComparison() {
  const key = document.getElementById("tourDest").value;
  const t = TOURS[key];
  const nights = t.days - 1;
  const diyEur = t.diyFlightEur + t.hostelEur * nights + t.foodEur * t.days + t.extraEur;
  const tourRealMinEur = t.tourMinEur + t.foodEur * 0.6 * t.days;
  const diffEur = Math.round(tourRealMinEur - diyEur);
  const pct = Math.round((diffEur / tourRealMinEur) * 100);
  const flightTry = t.diyFlightEur * EUR_TRY;

  document.getElementById("tourResult").innerHTML = `
    <div class="card">
      <strong style="font-size:14px;">${t.title}</strong>
      <div class="row" style="margin-top:8px;">
        <div><span class="small">🎒 Bireysel (DIY)</span><div class="price" style="color:#10b981;">${fmtTry(diyEur)}</div></div>
        <div style="text-align:right;"><span class="small">🚌 Tur (Tatilsepeti/Jolly/ETS)</span><div class="price">${fmtTry(t.tourMinEur)}+</div></div>
      </div>
      <div class="small" style="margin-top:6px;">
        • Bireysel Uçak: <strong>${fmtTry(t.diyFlightEur)}</strong> | Hostel: <strong>${fmtTry(t.hostelEur * nights)}</strong><br/>
        • Tur Aralığı: <strong>${fmtTry(t.tourMinEur)} – ${fmtTry(t.tourMaxEur)}</strong> (yemek/tek kişi farkı hariç)
      </div>
      <div class="tip" style="border-color:#10b981;">
        ✅ <strong>Sonuç:</strong> Bireysel gitmek tura göre yaklaşık <strong>${fmtTry(diffEur)} (%${pct}) daha ucuz!</strong><br/>
        ${t.note}
      </div>
      ${flightTry > 22000 ? `<div class="tip" style="border-color:#f97316;background:rgba(249,115,22,0.12);">💡 <strong>Öğrenci Bütçe Uyarısı:</strong> Bu rotada sadece uçak ${fmtTry(t.diyFlightEur)} civarında. 30.000 ₺ altı tam tatil için <strong>Üsküp, Saraybosna, Belgrad veya Tiflis</strong> çok daha avantajlı!</div>` : ""}
      <div class="links">
        <a class="btn btn-ghost" href="${t.tourUrl}" target="_blank">Tatilsepeti Turlarına Bak →</a>
        <a class="btn" href="https://www.kiwi.com/tr/search/results/IST/${key}/${futureDate(40)}/${futureDate(40 + t.days)}?sortBy=price" target="_blank">Bireysel Uçak Ara →</a>
      </div>
    </div>`;
}

async function loadDeals() {
  const box = document.getElementById("dealsBox");
  box.innerHTML = "🔥 Canlı kampanyalar çekiliyor...";
  const items = [];
  for (const src of [
    { name: "UcuzaUçak TR", url: "https://ucuzaucak.net/feed/" },
    { name: "Travel-Dealz", url: "https://travel-dealz.com/feed/" }
  ]) {
    try {
      const r = await fetch(src.url);
      if (!r.ok) continue;
      const xml = new DOMParser().parseFromString(await r.text(), "text/xml");
      const nodes = Array.from(xml.querySelectorAll("item")).slice(0, 5);
      nodes.forEach((n) => {
        items.push({
          src: src.name,
          title: n.querySelector("title")?.textContent || "",
          link: n.querySelector("link")?.textContent || "#"
        });
      });
    } catch (e) {}
  }
  box.innerHTML = items.length
    ? items.map((i) => `<div class="deal"><span class="badge b-orange" style="margin-right:5px;">${i.src}</span><a href="${i.link}" target="_blank">${i.title}</a></div>`).join("")
    : "Canlı RSS akışı alınamadı. İnternet bağlantını kontrol et.";
}

async function loadHolidays() {
  const box = document.getElementById("holBox");
  const cc = (document.getElementById("cfgCountry").value || "TR").toUpperCase();
  const year = new Date().getFullYear();
  try {
    const r = await fetch(`https://date.nager.at/api/v3/PublicHolidays/${year}/${cc}`);
    const list = await r.json();
    const today = new Date().toISOString().slice(0, 10);
    const upcoming = list.filter((h) => h.date >= today).slice(0, 5);
    box.innerHTML = upcoming.length
      ? upcoming.map((h) => `<div class="deal"><strong>${h.date}</strong> — ${h.localName}</div>`).join("")
      : "Bu yıl için kalan resmi tatil yok; gelecek yıl takvimini kontrol et.";
  } catch (e) {
    box.innerHTML = "Tatil verisi alınamadı.";
  }
}

document.getElementById("regionSel").addEventListener("change", () => renderPackages());
document.getElementById("daysInput").addEventListener("change", () => renderPackages());
document.getElementById("tourDest").addEventListener("change", renderTourComparison);
document.getElementById("refreshDeals").addEventListener("click", loadDeals);

document.getElementById("randomBtn").addEventListener("click", () => {
  const cheap = DESTS.filter((d) => d.flightEur * EUR_TRY <= 20000);
  const pick = cheap[Math.floor(Math.random() * cheap.length)];
  renderPackages([pick]);
});

document.getElementById("saveCfgBtn").addEventListener("click", async () => {
  const cfg = {
    userEmail: document.getElementById("cfgEmail").value,
    homeCity: document.getElementById("cfgCity").value,
    countryCode: document.getElementById("cfgCountry").value.toUpperCase()
  };
  await chrome.storage.local.set(cfg);
  document.getElementById("cfgStatus").textContent = "✅ Eklenti ayarları kaydedildi!";
  // Yerel UcuzaKaç sunucusu açıksa ona da senkronla
  fetch("http://127.0.0.1:8765/api/profile", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ home_city: cfg.homeCity, country_code: cfg.countryCode, recipient_email: cfg.userEmail })
  }).catch(() => {});
});

document.getElementById("sendMailBtn").addEventListener("click", async () => {
  const status = document.getElementById("cfgStatus");
  status.textContent = "📧 Yerel UcuzaKaç sunucusu üzerinden bülten tetikleniyor...";
  try {
    const r = await fetch("http://127.0.0.1:8765/api/mail/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ recipient_email: document.getElementById("cfgEmail").value, dry_run: false, live_flight_lookup: false })
    });
    const j = await r.json();
    status.textContent = j.status || "Tamamlandı!";
  } catch (e) {
    status.textContent = "⚠️ Mail göndermek için önce yerel uygulamayı (start_tray.bat) çalıştır.";
  }
});

// Başlangıçta kayıtlı ayarları ve canlı kuru yükle
chrome.storage.local.get(["userEmail", "homeCity", "countryCode"]).then((s) => {
  if (s.userEmail) document.getElementById("cfgEmail").value = s.userEmail;
  if (s.homeCity) document.getElementById("cfgCity").value = s.homeCity;
  if (s.countryCode) document.getElementById("cfgCountry").value = s.countryCode;
  loadFx();
});
