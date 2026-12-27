// UcuzaKaç Chrome/Edge Manifest V3 Service Worker
// Periyodik olarak canlı kampanya ve yaklaşan resmi tatil penceresini kontrol eder.

chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.local.set({
    userEmail: "emir.ornek@metu.edu.tr",
    homeCity: "Istanbul",
    homeAirports: "IST,SAW",
    countryCode: "TR",
    maxRtFlightTry: 30000,
    maxOwFlightTry: 20000
  });
  chrome.alarms.create("ucuzakac_radar", { periodInMinutes: 180 });
  checkUpcomingHolidayBadge();
});

chrome.alarms.onAlarm.addListener((alarm) => {
  if (alarm.name === "ucuzakac_radar") {
    checkUpcomingHolidayBadge();
  }
});

async function checkUpcomingHolidayBadge() {
  try {
    const data = await chrome.storage.local.get(["countryCode"]);
    const cc = (data.countryCode || "TR").toUpperCase();
    const year = new Date().getFullYear();
    const res = await fetch(`https://date.nager.at/api/v3/PublicHolidays/${year}/${cc}`);
    if (!res.ok) return;
    const holidays = await res.json();
    const now = new Date();
    const upcoming = holidays.find((h) => {
      const d = new Date(h.date);
      const diffDays = Math.ceil((d - now) / (1000 * 60 * 60 * 24));
      return diffDays >= 20 && diffDays <= 65;
    });
    if (upcoming) {
      chrome.action.setBadgeText({ text: "FIRSAT" });
      chrome.action.setBadgeBackgroundColor({ color: "#f97316" });
    } else {
      chrome.action.setBadgeText({ text: "" });
    }
  } catch (e) {
    // Offline sessizce geç
  }
}
