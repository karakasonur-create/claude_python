from openpyxl import Workbook
from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                              GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.styles.numbers import FORMAT_TEXT

wb = Workbook()
ws = wb.active
ws.title = "Bülten Takip"

# ── Renkler ────────────────────────────────────────────────────────────────────
MC_RED    = "FFEB001B"
MC_DARK   = "FF1A1A1A"
MC_ORANGE = "FFF79E1B"
HEADER_BG = "FF2C2C2C"
SUBHDR_BG = "FF4A4A4A"
ALT_ROW   = "FFF5F5F5"
WHITE     = "FFFFFFFF"
YELLOW    = "FFFFFF99"
GREEN_BG  = "FFE8F8EE"
BLUE_BG   = "FFE8F0FF"
ORANGE_BG = "FFFFF0E0"
BORDER_C  = "FFD0D0D0"

def side(style="thin", color=BORDER_C):
    return Side(style=style, color=color)

def full_border(style="thin"):
    s = side(style)
    return Border(left=s, right=s, top=s, bottom=s)

def thick_border():
    return Border(left=side("medium","FF888888"), right=side("medium","FF888888"),
                  top=side("medium","FF888888"), bottom=side("medium","FF888888"))

def hdr_font(sz=10, bold=True, color="FFFFFFFF"):
    return Font(name="Arial", size=sz, bold=bold, color=color)

def body_font(sz=9, bold=False, color="FF1A1A1A"):
    return Font(name="Arial", size=sz, bold=bold, color=color)

def fill(color):
    return PatternFill("solid", fgColor=color)

def center(wrap=False):
    return Alignment(horizontal="center", vertical="center", wrap_text=wrap)

def left(wrap=True):
    return Alignment(horizontal="left", vertical="center", wrap_text=wrap)

# ── Başlık satırı (Satır 1) ────────────────────────────────────────────────────
ws.merge_cells("A1:T1")
ws["A1"] = "Mastercard Bülten Takip Listesi"
ws["A1"].font = Font(name="Arial", size=14, bold=True, color="FFFFFFFF")
ws["A1"].fill = fill(MC_DARK)
ws["A1"].alignment = center()
ws.row_dimensions[1].height = 28

# ── Kolon grup başlıkları (Satır 2) ───────────────────────────────────────────
groups = [
    ("A2:G2", "BÜLTENİN KENDİSİ",       HEADER_BG),
    ("H2:K2", "TEKNİK DEĞİŞİKLİK",       HEADER_BG),
    ("L2:O2", "ETKİ ANALİZİ",            HEADER_BG),
    ("P2:T2", "TAKİP & DURUM",           MC_RED),
]
for rng, lbl, bg in groups:
    ws.merge_cells(rng)
    ws[rng.split(":")[0]] = lbl
    ws[rng.split(":")[0]].font = hdr_font(9)
    ws[rng.split(":")[0]].fill = fill(bg)
    ws[rng.split(":")[0]].alignment = center()
ws.row_dimensions[2].height = 18

# ── Kolon başlıkları (Satır 3) ────────────────────────────────────────────────
headers = [
    # Bültenin Kendisi
    "Bülten No",
    "Başlık",
    "Yayım Tarihi",
    "Efektif Tarih",
    "Release",
    "Audience",
    "Sistem",
    # Teknik Değişiklik
    "Etkilenen DE(ler)",
    "Değişiklik Tipi",
    "Kapsam (Auth/Clearing)",
    "Action Indicator",
    # Etki Analizi
    "Acquirer Etkisi",
    "Issuer Etkisi",
    "Clearing Etkisi",
    "Test Gerekli mi?",
    # Takip & Durum
    "Analiz Durumu",
    "PDF Rapor",
    "BKM ile Test",
    "İmplementasyon Durumu",
    "Notlar / Açıklamalar",
]
for col, hdr in enumerate(headers, 1):
    cell = ws.cell(row=3, column=col, value=hdr)
    cell.font = hdr_font(8, bold=True, color="FFFFFFFF")
    cell.fill = fill(SUBHDR_BG)
    cell.alignment = center(wrap=True)
    cell.border = full_border()
ws.row_dimensions[3].height = 30

# ── Veri satırları ─────────────────────────────────────────────────────────────
bulletins = [
    {
        "no": "GLB 13373.1",
        "title": "Introducing Transit Transaction Type Indicators",
        "pub": "21.04.2026",
        "eff": "23.10.2026",
        "rel": "26.Q4",
        "aud": "Acquirer, Issuer",
        "sys": "DMAS, DMCS",
        "des": "DE48.SE64.SF1",
        "type": "Yeni Değer (2 adet) + Rename",
        "scope": "Auth + Clearing",
        "action": "Mandated",
        "acq": "Value 09 ve 10'u 0100 mesajında göndermeli",
        "iss": "Value 09 ve 10'u 0100'de parse etmeli, risk kurallarını güncellemeli",
        "clr": "PDS0210.SF1'de Value 09 ve 10 desteklenmeli (1240, 1442)",
        "test": "Evet",
        "anlz": "Tamamlandı",
        "pdf": "GLB_13373_1_Ozet_v2.pdf",
        "bkm": "Planlandı",
        "impl": "Beklemede",
        "notes": "Value 02 rename: Real-time Authorized → Deferred Retail-like. Spec 26.Q4'te güncellenecek.",
    },
    {
        "no": "GLB 13388.1",
        "title": "Introducing New Values to Digital Commerce Solutions Indicators",
        "pub": "21.04.2026",
        "eff": "23.10.2026",
        "rel": "26.Q4",
        "aud": "Acquirer, Issuer",
        "sys": "DMAS, DMCS",
        "des": "DE48.SE48.SF02, DE48.SE48.SF03",
        "type": "Yeni Değer (3 program tipi)",
        "scope": "Auth + Clearing",
        "action": "Mandated",
        "acq": "0110'da gelen SF02/SF03 yeni değerleri parse etmeli; alfabetik değer ilk kez bu bültenle geliyor",
        "iss": "0100'de gelen SF02/SF03 yeni değerleri parse etmeli; Tolling/Power&Go risk profili değerlendirilmeli",
        "clr": "PDS0020.SF02 ve SF03'te yeni değerler desteklenmeli (1240)",
        "test": "Evet",
        "anlz": "Tamamlandı",
        "pdf": "GLB_13388_1_Ozet_v2.pdf",
        "bkm": "Planlandı",
        "impl": "Beklemede",
        "notes": "SF02 ve SF03'te alfabetik değer (B, B0) ilk kez tanımlanıyor. Sistemlerin bu veri tipini handle edebilmesi kritik.",
    },
    {
        "no": "GLB 13286.2",
        "title": "Advancing Authorization Processing Through Marketplace Services",
        "pub": "16.06.2026",
        "eff": "10.11.2026",
        "rel": "26.Q4",
        "aud": "Issuer",
        "sys": "DMAS",
        "des": "DE48.SE71 (Yeni Value), DE119.SE011 (Yeni Subelement)",
        "type": "Yeni Değer + Yeni Subelement + Yeni DE",
        "scope": "Auth",
        "action": "Optional",
        "acq": "Etkilenmiyor",
        "iss": "DE48.SE71 Value 40 ve DE119.SE011 (SF001, SF002) parse edilmeli; DE119 ilk kez tanımlanıyor",
        "clr": "Etkilenmiyor",
        "test": "Evet (Opsiyonel katılım için)",
        "anlz": "Tamamlandı",
        "pdf": "GLB_13286_2_Ozet.pdf",
        "bkm": "Planlandı",
        "impl": "Beklemede",
        "notes": "Opsiyonel bülten. Marketplace Services'e katılım kararı alınması gerekiyor. DE119 bu bültenle ilk kez tanımlanmaktadır.",
    },
    {
        "no": "GLB 13288.2",
        "title": "Introducing Message Reason Codes for Fee Collection",
        "pub": "16.06.2026",
        "eff": "23.10.2026",
        "rel": "26.Q4",
        "aud": "Acquirer, Issuer",
        "sys": "DMCS",
        "des": "DE25 (Message Reason Code)",
        "type": "Yeni Değer (10 adet: 7640–7649) + Yeni Edit",
        "scope": "Clearing",
        "action": "Mandated",
        "acq": "DE25 değerlerini (7640-7649) tanımalı; opt-in olmadan 1740 gönderilirse Error 2688 alınır",
        "iss": "DE25 değerlerini (7640-7649) tanımalı ve 1740 mesajlarını doğru işlemeli",
        "clr": "Fee Collection (Other)/1740 mesajlarında DE25 yeni değerleri desteklenmeli. IPM MPE güncellemeleri uygulanmalı.",
        "test": "Hayır (Auth değişikliği yok)",
        "anlz": "Tamamlandı",
        "pdf": "GLB_13288_2_Ozet.pdf",
        "bkm": "Gerekmiyor",
        "impl": "Beklemede",
        "notes": "Error 2688: opt-in olmayan müşteri 1740 gönderirse hata alır. IPM MPE: IP0011T1, IP0015T1, IP0025T1, IP0097T1 güncellenecek.",
    },
]

row_fills = [WHITE, ALT_ROW]
for i, b in enumerate(bulletins):
    r = i + 4
    row_data = [
        b["no"], b["title"], b["pub"], b["eff"], b["rel"],
        b["aud"], b["sys"], b["des"], b["type"], b["scope"],
        b["action"], b["acq"], b["iss"], b["clr"], b["test"],
        b["anlz"], b["pdf"], b["bkm"], b["impl"], b["notes"],
    ]
    bg = row_fills[i % 2]
    for col, val in enumerate(row_data, 1):
        cell = ws.cell(row=r, column=col, value=val)
        cell.font = body_font()
        cell.border = full_border()
        cell.alignment = left(wrap=True)

        # Özel renklendirmeler
        if col == 1:   # Bülten No — bold
            cell.font = body_font(bold=True, color=MC_DARK)
        if col == 11:  # Action Indicator
            if val == "Mandated":
                cell.fill = fill("FFFFCCCC")
                cell.font = body_font(bold=True, color="FFCC0000")
            elif val == "Optional":
                cell.fill = fill("FFFFEEDD")
                cell.font = body_font(bold=True, color="FFCC7700")
            cell.alignment = center(wrap=False)
        if col == 15:  # Test Gerekli
            if val == "Evet":
                cell.fill = fill(GREEN_BG)
            elif val == "Hayır":
                cell.fill = fill(ALT_ROW)
            cell.alignment = center(wrap=False)
        if col == 16:  # Analiz Durumu
            cell.fill = fill(GREEN_BG)
            cell.font = body_font(bold=True, color="FF1A7A3A")
            cell.alignment = center(wrap=False)
        if col == 17:  # PDF Rapor
            cell.fill = fill(BLUE_BG)
            cell.alignment = center(wrap=False)
        if col == 18:  # BKM ile Test
            cell.fill = fill(ORANGE_BG)
            cell.alignment = center(wrap=False)
        if col == 19:  # İmplementasyon Durumu
            cell.fill = fill(YELLOW)
            cell.alignment = center(wrap=False)
        if col not in [11, 15, 16, 17, 18, 19]:
            cell.fill = fill(bg)

    ws.row_dimensions[r].height = 55

# ── Kolon genişlikleri ─────────────────────────────────────────────────────────
col_widths = [
    14,   # A  Bülten No
    40,   # B  Başlık
    13,   # C  Yayım Tarihi
    13,   # D  Efektif Tarih
    8,    # E  Release
    22,   # F  Audience
    18,   # G  Sistem
    32,   # H  Etkilenen DE
    28,   # I  Değişiklik Tipi
    16,   # J  Kapsam
    14,   # K  Action Indicator
    38,   # L  Acquirer Etkisi
    38,   # M  Issuer Etkisi
    38,   # N  Clearing Etkisi
    14,   # O  Test Gerekli
    16,   # P  Analiz Durumu
    30,   # Q  PDF Rapor
    16,   # R  BKM ile Test
    20,   # S  İmplementasyon Durumu
    45,   # T  Notlar
]
for i, w in enumerate(col_widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w

# ── Sütunları dondur (bülten no + başlık sabit kalsın) ────────────────────────
ws.freeze_panes = "C4"

# ── Kılavuz çizgilerini kapat ──────────────────────────────────────────────────
ws.sheet_view.showGridLines = False

# ── Filtre ekle ────────────────────────────────────────────────────────────────
ws.auto_filter.ref = f"A3:T{3 + len(bulletins)}"

# ── Yazdırma ayarları ─────────────────────────────────────────────────────────
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToPage = True
ws.page_setup.fitToWidth = 1

wb.save("/mnt/user-data/outputs/Mastercard_Bulten_Takip.xlsx")
print("Excel oluşturuldu.")
