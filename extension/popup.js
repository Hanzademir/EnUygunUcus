// UcuzaKaç Chrome/Edge Eklentisi — Bağımsız + Yerel Sunucu Destekli
let EUR_TRY = 42.5;

const DESTS = [
  { code: "SKP", city: "Üsküp", country: "Kuzey Makedonya", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 80, hostelEur: 11, foodEur: 13, tip: "Ohrid Gölü'ne otobüsle 3 saatte geçebilirsin; yemek ve hostel Avrupa'daki en düşük seviyede." },
  { code: "SJJ", city: "Saraybosna", country: "Bosna-Hersek", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 95, hostelEur: 13, foodEur: 15, tip: "SAW çıkışlı AJet ve Pegasus seferleri en ekonomik; Mostar treni yaklaşık 7 €." },
  { code: "BEG", city: "Belgrad", country: "Sırbistan", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 100, hostelEur: 15, foodEur: 18, tip: "Hafta sonu kaçamağı için uygun; şehir içi otobüsler ücretsiz veya çok ucuz." },
  { code: "TIA", city: "Tiran", country: "Arnavutluk", region: "balkanlar", visa: "Vizesiz 90 gün", flightEur: 88, hostelEur: 12, foodEur: 15, tip: "4 arkadaş araç kiralayarak güney sahillerini kişi başı düşük maliyetle gezebilirsin." },
  { code: "TBS", city: "Tiflis", country: "Gürcistan", region: "kafkasya", visa: "Yeni TC kimlikle", flightEur: 85, hostelEur: 10, foodEur: 14, tip: "Pasaport gerekmez; metro ve yerel yemekler öğrenci bütçesine çok uygun." },
  { code: "GYD", city: "Bakü", country: "Azerbaycan", region: "kafkasya", visa: "Kimlikle 90 gün", flightEur: 110, hostelEur: 11, foodEur: 15, tip: "AJet SAW ve ESB çıkışlı kampanyaları 90 € bandına düşebiliyor." },
  { code: "KIX", city: "Osaka / Kyoto", country: "Japonya", region: "japonya", visa: "Vizesiz 90 gün", flightEur: 520, hostelEur: 20, foodEur: 25, tip: "Çin ve Seul aktarmalı Osaka uçuşları genelde Tokyo'dan daha ucuz; Agoda kapsül otellerini incele." },
  { code: "NRT", city: "Tokyo", country: "Japonya", region: "japonya", visa: "Vizesiz 90 gün", flightEur: 550, hostelEur: 24, foodEur: 28, tip: "Direkt THY yerine Seul, Pekin veya Guangzhou aktarmalı biletleri tara." },
  { code: "ICN", city: "Seul", country: "Güney Kore", region: "japonya", visa: "Vizesiz (K-ETA)", flightEur: 500, hostelEur: 18, foodEur: 22, tip: "Seul-Osaka arası düşük bütçeli uçuşlarla iki ülkeyi tek rotada birleştirebilirsin." },
  { code: "BKK", city: "Bangkok", country: "Tayland", region: "asya", visa: "Vizesiz 60 gün", flightEur: 440, hostelEur: 9, foodEur: 14, tip: "Air Arabia (SAW -> Sharjah -> BKK) sıkça en düşük aktarmalı fiyatı verir." },
  { code: "KUL", city: "Kuala Lumpur", country: "Malezya", region: "asya", visa: "Vizesiz 90 gün", flightEur: 450, hostelEur: 10, foodEur: 14, tip: "AirAsia merkezi olduğu için Bali, Singapur veya Japonya'ya ucuz geçiş noktasıdır." },
  { code: "ASR", city: "Kapadokya", country: "Türkiye", region: "yurtici", visa: "Yurt içi", flightEur: 50, hostelEur: 13, foodEur: 11, tip: "Göreme mağara hostelleri bahar ve sonbahar aylarında ekonomik." },
  { code: "AYT", city: "Antalya / Kaş", country: "Türkiye", region: "yurtici", visa: "Yurt içi", flightEur: 55, hostelEur: 14, foodEur: 12, tip: "Olimpos ve Kaş pansiyonları Mayıs ve Eylül dönemlerinde yarı fiyatına iner." }
];

const TOURS = {
  TYO: { title: "Japonya (8 gün)", days: 8, tourMinEur: 2450, tourMaxEur: 3450, diyFlightEur: 540, hostelEur: 22, foodEur: 26, extraEur: 130, tourUrl: "https://www.tatilsepeti.com/japonya-turlari", note: "Turlarda öğle-akşam yemekleri ve tek kişi oda farkı (~500 €) genelde hariçtir." },
  BEG: { title: "Büyük Balkanlar (5 gün)", days: 5, tourMinEur: 449, tourMaxEur: 779, diyFlightEur: 100, hostelEur: 14, foodEur: 16, extraEur: 35, tourUrl: "https://www.tatilsepeti.com/balkan-turlari", note: "Ekstra tur paketleri (+150 €) eklendiğinde bireysel plan yarı fiyatına iner." },
  SKP: { title: "Kısa Balkanlar (4 gün)", days: 4, tourMinEur: 299, tourMaxEur: 489, diyFlightEur: 80, hostelEur: 11, foodEur: 13, extraEur: 25, tourUrl: "https://www.tatilsepeti.com/balkan-turlari", note: "SAW çıkışlı AJet veya Pegasus + hostel ile 4 gün çok daha ekonomik." },
  TBS: { title: "Gürcistan (4 gün)", days: 4, tourMinEur: 329, tourMaxEur: 499, diyFlightEur: 85, hostelEur: 10, foodEur: 14, extraEur: 20, tourUrl: "https://www.tatilsepeti.com/gurcistan-turlari", note: "Tiflis metro ve yemek fiyatları düşük olduğu için bireysel plan avantajlı." },
  BKK: { title: "Tayland (7 gün)", days: 7, tourMinEur: 1299, tourMaxEur: 1799, diyFlightEur: 440, hostelEur: 9, foodEur: 14, extraEur: 45, tourUrl: "https://www.tatilsepeti.com/tayland-turlari", note: "Hostel 9 € ve yemek 14 € bandında; bireysel plan %50 üzeri tasarruf sağlar." }
};

function fmtTry(eur) {
  return Math.round(eur * EUR_TRY).toLocaleString("tr-TR") + " ₺";
}

function futureDate(days) {
  const d = new Date();
  d.setDate(d.getDate() + days);
  return d.toISOString().slice(0, 10);
}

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
        document.getElementById("fxLabel").textContent = `1 EUR = ${EUR_TRY.toFixed(2)} TRY`;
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
  document.getElementById("pkgList").innerHTML = list.map((d) => {
    const flightTry = d.flightEur * EUR_TRY;
    const totalEur = d.flightEur + d.hostelEur * nights + d.foodEur * days;
    const overBudget = flightTry > 30000;
    const gfUrl = `https://www.google.com/travel/flights?q=Flights%20from%20IST%20to%20${d.code}%20on%20${dep}%20through%20${ret}&curr=TRY`;
    const kiwiUrl = `https://www.kiwi.com/tr/search/results/IST/${d.code}/${dep}/${ret}?sortBy=price`;
    const stayUrl = d.region === "japonya" || d.region === "asya"
      ? `https://www.agoda.com/search?city=${encodeURIComponent(d.city)}&checkIn=${dep}&checkOut=${ret}&sort=priceLowToHigh`
      : `https://www.hostelworld.com/st/hostels/?search_keywords=${encodeURIComponent(d.city)}&dateFrom=${dep}&dateTo=${ret}`;

    return `
      <article class="card">
        <div class="route-strip">
          <span>IST/SAW — ${d.code}</span>
          <span>${d.visa}</span>
        </div>
        <div class="row">
          <strong style="font-size:15px;font-weight:500;">${d.city}, ${d.country}</strong>
          <span class="price">${fmtTry(totalEur)}</span>
        </div>
        <div class="meta" style="margin-top:4px;">
          Uçak <span class="mono">${fmtTry(d.flightEur)}</span> · Hostel (${nights}g) <span class="mono">${fmtTry(d.hostelEur * nights)}</span>
        </div>
        ${overBudget ? `<p class="warn-note">Uçuş 30.000 ₺ öğrenci eşiğine yakın veya üzerinde. Daha düşük bütçe için Balkanlar veya Tiflis incelenebilir.</p>` : ""}
        <p class="note">${d.tip}</p>
        <div class="links">
          <a class="btn btn-primary" href="${gfUrl}" target="_blank">Google Flights</a>
          <a class="btn btn-secondary" href="${kiwiUrl}" target="_blank">Kiwi</a>
          <a class="btn btn-secondary" href="${stayUrl}" target="_blank">Hostel</a>
        </div>
      </article>`;
  }).join("");
}

function renderTourComparison() {
  const key = document.getElementById("tourDest").value;
  const t = TOURS[key];
  const nights = t.days - 1;
  const diyEur = t.diyFlightEur + t.hostelEur * nights + t.foodEur * t.days + t.extraEur;
  const tourRealMinEur = t.tourMinEur + t.foodEur * 0.6 * t.days;
  const diffEur = Math.round(tourRealMinEur - diyEur);
  const pct = Math.round((diffEur / tourRealMinEur) * 100);
  const maxEur = Math.max(diyEur, tourRealMinEur, 1);
  const diyW = Math.round((diyEur / maxEur) * 100);
  const tourW = Math.round((tourRealMinEur / maxEur) * 100);

  document.getElementById("tourResult").innerHTML = `
    <article class="card">
      <div class="row" style="margin-bottom:10px;">
        <strong style="font-size:15px;font-weight:500;">${t.title}</strong>
        <span class="mono" style="font-size:12px;color:var(--positive);">-%${pct} bireysel</span>
      </div>

      <div class="row"><span class="meta">Bireysel öğrenci planı</span><span class="mono">${fmtTry(diyEur)}</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${diyW}%;background:var(--accent);"></div></div>

      <div class="row"><span class="meta">Tur (Tatilsepeti / Jolly / ETS + yemek)</span><span class="mono">${fmtTry(tourRealMinEur)}</span></div>
      <div class="bar-track"><div class="bar-fill" style="width:${tourW}%;background:var(--raised-hover);"></div></div>

      <p class="note">Bireysel gitmek tura göre yaklaşık <strong style="color:var(--text);">${fmtTry(diffEur)}</strong> daha ucuz. ${t.note}</p>

      <div class="links">
        <a class="btn btn-primary" href="https://www.kiwi.com/tr/search/results/IST/${key}/${futureDate(40)}/${futureDate(40 + t.days)}?sortBy=price" target="_blank">Bireysel uçuş ara</a>
        <a class="btn btn-secondary" href="${t.tourUrl}" target="_blank">Tatilsepeti turları</a>
      </div>
    </article>`;
}

async function loadDeals() {
  const box = document.getElementById("dealsBox");
  box.innerHTML = "Taranıyor";
  const items = [];
  for (const src of [
    { name: "UcuzaUçak", url: "https://ucuzaucak.net/feed/" },
    { name: "Travel-Dealz", url: "https://travel-dealz.com/feed/" }
  ]) {
    try {
      const r = await fetch(src.url);
      if (!r.ok) continue;
      const xml = new DOMParser().parseFromString(await r.text(), "text/xml");
      Array.from(xml.querySelectorAll("item")).slice(0, 5).forEach((n) => {
        items.push({
          src: src.name,
          title: n.querySelector("title")?.textContent || "",
          link: n.querySelector("link")?.textContent || "#"
        });
      });
    } catch (e) {}
  }
  box.innerHTML = items.length
    ? items.map((i) => `<div class="deal-row"><a href="${i.link}" target="_blank">${i.title}</a><span class="mono meta" style="flex-shrink:0;">${i.src}</span></div>`).join("")
    : "Canlı akış alınamadı";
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
      ? upcoming.map((h) => `<div class="deal-row"><span>${h.localName}</span><span class="mono meta">${h.date}</span></div>`).join("")
      : "Bu yıl için kalan resmi tatil yok";
  } catch (e) {
    box.innerHTML = "Tatil verisi alınamadı";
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
  document.getElementById("cfgStatus").textContent = "Ayarlar kaydedildi";
  fetch("http://127.0.0.1:8765/api/profile", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ home_city: cfg.homeCity, country_code: cfg.countryCode, recipient_email: cfg.userEmail })
  }).catch(() => {});
});

document.getElementById("sendMailBtn").addEventListener("click", async () => {
  const status = document.getElementById("cfgStatus");
  status.textContent = "Bülten hazırlanıyor";
  try {
    const r = await fetch("http://127.0.0.1:8765/api/mail/send", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ recipient_email: document.getElementById("cfgEmail").value, dry_run: false, live_flight_lookup: false })
    });
    const j = await r.json();
    status.textContent = j.status || "Tamamlandı";
  } catch (e) {
    status.textContent = "Mail için yerel sunucuyu (start_tray.bat) çalıştır";
  }
});

chrome.storage.local.get(["userEmail", "homeCity", "countryCode"]).then((s) => {
  if (s.userEmail) document.getElementById("cfgEmail").value = s.userEmail;
  if (s.homeCity) document.getElementById("cfgCity").value = s.homeCity;
  if (s.countryCode) document.getElementById("cfgCountry").value = s.countryCode;
  loadFx();
});
