"""UcuzaKaç tanıtım videosu (assets/demo.mp4) ve GitHub README GIF'i (assets/demo.gif) üretici."""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SLIDES_DIR = ASSETS / "_promo_slides"
SLIDES_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1280, 720
BG = (7, 13, 25)
CARD = (13, 22, 40)
BORDER = (30, 46, 77)
CYAN = (6, 182, 212)
ORANGE = (249, 115, 22)
GREEN = (16, 185, 129)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _base_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    # Subtle radar grid circles on top-right
    for r in (140, 240, 340, 440):
        draw.ellipse((W - 220 - r, 120 - r, W - 220 + r, 120 + r), outline=(18, 34, 62), width=2)
    # Top accent bar
    draw.rectangle((0, 0, W, 6), fill=CYAN)
    return img, draw


def _pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg: tuple[int, int, int], fg: tuple[int, int, int]) -> int:
    f = _font(20, bold=True)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 18, 8
    draw.rounded_rectangle((x, y, x + tw + pad_x * 2, y + th + pad_y * 2), radius=999, fill=bg)
    draw.text((x + pad_x, y + pad_y - 2), text, font=f, fill=fg)
    return x + tw + pad_x * 2 + 12


def make_slide_1() -> Path:
    img, draw = _base_canvas()
    logo_path = ASSETS / "logo.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA").resize((190, 190), Image.Resampling.LANCZOS)
        img.paste(logo, (90, 140), logo)

    _pill(draw, 320, 145, "TÜRKİYE TABANLI AÇIK KAYNAK SEYAHAT MCP & MASAÜSTÜ UYGULAMASI", (16, 48, 66), (103, 232, 249))
    draw.text((320, 205), "UcuzaKaç", font=_font(82, bold=True), fill=TEXT)
    draw.text((320, 305), "Öğrenci Bütçesiyle Vizesiz Uçuş, Hostel, Araç & Kampanya Radarı", font=_font(30, bold=False), fill=MUTED)

    x = 90
    for label in ["IST + SAW Canlı Tarama", "Vizesiz Balkanlar & Japonya/Asya", "Aktarmalı Hack Motoru", "Sistem Tepsisi & Pop-up"]:
        x = _pill(draw, x, 430, label, CARD, TEXT)

    draw.rounded_rectangle((90, 520, W - 90, 625), radius=16, fill=CARD, outline=BORDER, width=2)
    draw.text((125, 548), "Claude Desktop • Antigravity • Cursor • VS Code MCP + Windows Masaüstü Uygulaması", font=_font(24, bold=True), fill=ORANGE)
    draw.text((125, 585), "Sıfır API anahtarı ile kutudan çıktığı gibi çalışır  •  github.com/Hanzademir/EnUygunUcus", font=_font(20), fill=MUTED)

    out = SLIDES_DIR / "slide_1.png"
    img.save(out)
    return out


def make_slide_2() -> Path:
    img, draw = _base_canvas()
    _pill(draw, 80, 60, "01 • VİZESİZ ÖĞRENCİ PAKET PLANLAYICI", (20, 55, 72), (103, 232, 249))
    draw.text((80, 118), "Uçak + Hostel + Yemek = Tek Ekranda Toplam Maliyet", font=_font(42, bold=True), fill=TEXT)
    draw.text((80, 175), "Bölge ve uzaklık seç (Balkanlar, Kafkasya, Japonya, Asya, Yurt İçi) — aktarmalı en ucuzları yakala.", font=_font(22), fill=MUTED)

    cards = [
        ("Üsküp, Kuzey Makedonya", "Vizesiz • 90 Gün • 4 Gün", "7.450 ₺", "Uçak: 3.190 ₺ (SAW)\nHostel: 1.400 ₺ (3 gece)\nYemek/Ulaşım: 2.860 ₺", "CANLI FİYAT", GREEN),
        ("Tokyo / Osaka, Japonya", "Vizesiz • 90 Gün • 8 Gün", "36.900 ₺", "Uçak: 19.500 ₺ (Çin Aktarma)\nKapsül/Hostel: 6.950 ₺\nYemek/Metro: 10.450 ₺", "AKTARMA HACK", ORANGE),
        ("Tiflis, Gürcistan", "Sadece TC Kimlikle! • 4 Gün", "6.890 ₺", "Uçak: 3.600 ₺ (SAW)\nHostel: 1.280 ₺ (3 gece)\nYemek/Metro: 2.010 ₺", "PASAPORTSÜZ", CYAN),
    ]
    cx = 80
    for title, sub, price, details, badge, col in cards:
        draw.rounded_rectangle((cx, 245, cx + 355, 630), radius=18, fill=CARD, outline=BORDER, width=2)
        _pill(draw, cx + 22, 268, badge, (18, 38, 56), col)
        draw.text((cx + 22, 322), title, font=_font(24, bold=True), fill=TEXT)
        draw.text((cx + 22, 358), sub, font=_font(17), fill=MUTED)
        draw.text((cx + 22, 405), price, font=_font(40, bold=True), fill=ORANGE)
        draw.text((cx + 22, 468), details, font=_font(19), fill=TEXT, spacing=10)
        cx += 382

    out = SLIDES_DIR / "slide_2.png"
    img.save(out)
    return out


def make_slide_3() -> Path:
    img, draw = _base_canvas()
    _pill(draw, 80, 60, "02 • CANLI KAMPANYA, TATİL TAKVİMİ & E-POSTA BÜLTENİ", (60, 32, 18), (253, 186, 116))
    draw.text((80, 118), "Resmi Tatilden 1-2 Ay Önce Otomatik Fırsat Maili", font=_font(42, bold=True), fill=TEXT)
    draw.text((80, 175), "Türkiye veya seçtiğin ülkenin takvimine göre izin birleştirme günlerini bulur, konseptli HTML mail atar.", font=_font(22), fill=MUTED)

    # Left card: Holiday & RSS
    draw.rounded_rectangle((80, 245, 620, 630), radius=18, fill=CARD, outline=BORDER, width=2)
    draw.text((110, 272), "Canlı Kampanya & Error Fare Radarı", font=_font(25, bold=True), fill=CYAN)
    lines = [
        "• Ucuza Uçak (TR) — Pegasus / AJet / THY kampanyaları",
        "• Travel-Dealz — Avrupa & İstanbul çıkışlı Japonya/Asya",
        "• Secret Flying — Anlık hatalı fiyatlı (error fare) biletler",
        "• Enuygun, Ucuzabilet, Turna, Kiwi.com, Skiplagged",
        "• Hostelworld, Agoda, Booking, Otelz & Yolcu360",
    ]
    y = 330
    for ln in lines:
        draw.text((110, y), ln, font=_font(19), fill=TEXT)
        y += 52

    # Right card: Email & Calendar
    draw.rounded_rectangle((655, 245, W - 80, 630), radius=18, fill=CARD, outline=BORDER, width=2)
    draw.text((685, 272), "Akıllı Tatil Takvimi & Konsept Bülten", font=_font(25, bold=True), fill=ORANGE)
    lines2 = [
        "• 23 Nisan / 19 Mayıs / 29 Ekim / Bayramlar",
        "• 'Pazartesi 1 gün izinle 4 gün tatil!' analizi",
        "• 30-60 gün önce erken rezervasyon uyarısı",
        "• Haftalık / Aylık şık HTML e-posta bülteni",
        "• Herhangi bir ülke kodu (TR, DE, GB, US) desteği",
    ]
    y = 330
    for ln in lines2:
        draw.text((685, y), ln, font=_font(19), fill=TEXT)
        y += 52

    out = SLIDES_DIR / "slide_3.png"
    img.save(out)
    return out


def make_slide_4() -> Path:
    img, draw = _base_canvas()
    _pill(draw, 80, 60, "03 • HEM MCP SUNUCUSU HEM MASAÜSTÜ POP-UP RADARI", (14, 58, 46), (110, 231, 183))
    draw.text((80, 118), "İster Yapay Zekanla Konuş, İster Sistem Tepsisinden Aç", font=_font(40, bold=True), fill=TEXT)

    # Left: MCP
    draw.rounded_rectangle((80, 215, 620, 560), radius=18, fill=CARD, outline=CYAN, width=2)
    draw.text((110, 245), "AI Ajanlar İçin 15+ MCP Aracı", font=_font(26, bold=True), fill=CYAN)
    mcp_lines = [
        '• "Bana 15.000 TL altı 5 günlük vizesiz rota planla"',
        '• "İstanbul\'dan Tokyo\'ya en ucuz aktarmalı uçuşu bul"',
        '• "Sıradaki resmi tatilde Balkanlar paketi yap"',
        '• "Bu hafta için konseptli seyahat bülteni mail at"',
        "Komut:  uv run ucuzakac-mcp",
    ]
    y = 305
    for ln in mcp_lines:
        draw.text((110, y), ln, font=_font(19), fill=TEXT)
        y += 46

    # Right: Desktop Tray & Pop-up
    draw.rounded_rectangle((655, 215, W - 80, 560), radius=18, fill=CARD, outline=ORANGE, width=2)
    draw.text((685, 245), "Windows Sistem Tepsisi & Mini Pop-up", font=_font(26, bold=True), fill=ORANGE)
    desk_lines = [
        "• Sağ altta sessizce çalışan sistem tepsisi ikonu",
        "• Tek tıkla açılan kompakt köşe Pop-up Radarı",
        "• 'Bana Rastgele Ucuz Kaçış Bul!' butonu",
        "• Fiyat düşünce anında Windows masaüstü bildirimi",
        "Komut:  uv run ucuzakac-desktop",
    ]
    y = 305
    for ln in desk_lines:
        draw.text((685, y), ln, font=_font(19), fill=TEXT)
        y += 46

    draw.text((80, 610), "Hemen Başla:  git clone https://github.com/Hanzademir/EnUygunUcus  &&  uv sync  &&  uv run ucuzakac-desktop", font=_font(22, bold=True), fill=CYAN)

    out = SLIDES_DIR / "slide_4.png"
    img.save(out)
    return out


def build_video() -> None:
    slides = [make_slide_1(), make_slide_2(), make_slide_3(), make_slide_4()]
    mp4_out = ASSETS / "demo.mp4"
    gif_out = ASSETS / "demo.gif"

    # 4 slides x 4s with 0.6s smooth fade transitions = ~14.2 seconds crisp 1280x720 30fps MP4
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "4.2", "-i", str(slides[0]),
        "-loop", "1", "-t", "4.2", "-i", str(slides[1]),
        "-loop", "1", "-t", "4.2", "-i", str(slides[2]),
        "-loop", "1", "-t", "4.5", "-i", str(slides[3]),
        "-filter_complex",
        (
            "[0:v]fps=30,format=yuv420p[v0];"
            "[1:v]fps=30,format=yuv420p[v1];"
            "[2:v]fps=30,format=yuv420p[v2];"
            "[3:v]fps=30,format=yuv420p[v3];"
            "[v0][v1]xfade=transition=fade:duration=0.6:offset=3.6[x01];"
            "[x01][v2]xfade=transition=slideleft:duration=0.6:offset=7.2[x02];"
            "[x02][v3]xfade=transition=fade:duration=0.6:offset=10.8[vout]"
        ),
        "-map", "[vout]",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(mp4_out),
    ]
    subprocess.run(cmd, check=True)

    # Also export a crisp lightweight 900px-wide animated GIF for GitHub README preview!
    gif_cmd = [
        "ffmpeg", "-y",
        "-i", str(mp4_out),
        "-vf", "fps=10,scale=900:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
        str(gif_out),
    ]
    subprocess.run(gif_cmd, check=True)

    # Clean up temp slides
    for s in slides:
        s.unlink(missing_ok=True)
    try:
        SLIDES_DIR.rmdir()
    except OSError:
        pass
    print(f"Promo video created: {mp4_out} ({mp4_out.stat().st_size // 1024} KB)")
    print(f"Promo GIF created:   {gif_out} ({gif_out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_video()
