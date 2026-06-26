from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, NextPageTemplate
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

# ── Fonts ──────────────────────────────────────────────────────────────────────
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV",    FONT_DIR + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B",  FONT_DIR + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I",  FONT_DIR + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", FONT_DIR + "DejaVuSans-BoldOblique.ttf"))
registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

R, B, I, BI = "DV", "DV-B", "DV-I", "DV-BI"

# ── Colors ─────────────────────────────────────────────────────────────────────
MC_RED      = HexColor("#EB001B")
MC_ORANGE   = HexColor("#F79E1B")
DARK        = HexColor("#1A1A1A")
MID         = HexColor("#4A4A4A")
LIGHT       = HexColor("#F5F5F5")
BORDER      = HexColor("#D0D0D0")
TH_BG       = HexColor("#2C2C2C")
SOFT_BLUE   = HexColor("#F0F4FF")
SOFT_GREEN  = HexColor("#F0FFF4")
SOFT_ORANGE = HexColor("#FFF8F0")

W, H = A4

def PS(name, **kw):
    return ParagraphStyle(name, **kw)

# ── Styles ─────────────────────────────────────────────────────────────────────
def build_styles():
    d = {}
    d['h1']        = PS('h1', fontName=B, fontSize=13, leading=17, textColor=DARK,
                         spaceBefore=14, spaceAfter=6)
    d['h2']        = PS('h2', fontName=B, fontSize=10.5, leading=14, textColor=DARK,
                         spaceBefore=8, spaceAfter=4)
    d['body']      = PS('body', fontName=R, fontSize=9.5, leading=14, textColor=MID,
                         alignment=TA_JUSTIFY, spaceAfter=5)
    d['bold']      = PS('bold', fontName=B, fontSize=9.5, leading=14, textColor=DARK,
                         spaceAfter=4)
    d['bullet']    = PS('bullet', fontName=R, fontSize=9.5, leading=14, textColor=MID,
                         leftIndent=14, spaceAfter=3)
    d['th']        = PS('th', fontName=B, fontSize=9, leading=12,
                         textColor=colors.white, alignment=TA_CENTER)
    d['tc']        = PS('tc', fontName=R, fontSize=9, leading=12,
                         textColor=DARK, alignment=TA_LEFT)
    d['tcc']       = PS('tcc', fontName=R, fontSize=9, leading=12,
                         textColor=DARK, alignment=TA_CENTER)
    d['caption']   = PS('caption', fontName=I, fontSize=8, leading=11,
                         textColor=HexColor("#888888"), alignment=TA_CENTER, spaceAfter=8)
    d['note_blue'] = PS('note_blue', fontName=I, fontSize=8.5, leading=13, textColor=MID,
                         backColor=SOFT_BLUE, leftIndent=6, rightIndent=6,
                         borderPad=6, spaceAfter=6)
    d['note_grn']  = PS('note_grn', fontName=I, fontSize=8.5, leading=13, textColor=MID,
                         backColor=SOFT_GREEN, leftIndent=6, rightIndent=6,
                         borderPad=6, spaceAfter=6)
    d['note_org']  = PS('note_org', fontName=I, fontSize=8.5, leading=13, textColor=MID,
                         backColor=SOFT_ORANGE, leftIndent=6, rightIndent=6,
                         borderPad=6, spaceAfter=6)
    d['ref']       = PS('ref', fontName=I, fontSize=8, textColor=HexColor("#888888"),
                         alignment=TA_CENTER)
    return d

# ── Canvas callbacks ───────────────────────────────────────────────────────────
def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(HexColor("#1A1A1A"))
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(MC_RED)
    canvas.rect(0, H - 8*mm, W, 8*mm, fill=1, stroke=0)
    canvas.setFillColor(MC_ORANGE)
    canvas.rect(0, H - 11*mm, W, 3*mm, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#EB001B")); canvas.setFillAlpha(0.12)
    canvas.circle(W - 30*mm, 38*mm, 55*mm, fill=1, stroke=0)
    canvas.setFillColor(HexColor("#F79E1B")); canvas.setFillAlpha(0.08)
    canvas.circle(W - 5*mm, 33*mm, 55*mm, fill=1, stroke=0)
    canvas.setFillAlpha(1.0)
    canvas.setFillColor(MC_RED)
    canvas.rect(18*mm, 55*mm, 2, H - 85*mm, fill=1, stroke=0)
    canvas.restoreState()

def draw_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BORDER)
    canvas.rect(0, 0, W, 10*mm, fill=1, stroke=0)
    canvas.setFont(R, 7)
    canvas.setFillColor(HexColor("#888888"))
    canvas.drawCentredString(W/2, 3.5*mm,
        "© 2026 Mastercard. Proprietary. All rights reserved.  |  "
        "GLB 13373.1 — Introducing Transit Transaction Type Indicators  |  "
        "Hazırlayan: Onur Karakaş")
    canvas.drawRightString(W - 15*mm, 3.5*mm, f"Sayfa {doc.page - 1}")
    canvas.restoreState()

# ── Table helpers ──────────────────────────────────────────────────────────────
BASE_TS = TableStyle([
    ('BACKGROUND',  (0,0), (-1,0), TH_BG),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT]),
    ('GRID',        (0,0), (-1,-1), 0.4, BORDER),
    ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING',  (0,0), (-1,-1), 5),
    ('BOTTOMPADDING',(0,0),(-1,-1), 5),
    ('LEFTPADDING', (0,0), (-1,-1), 6),
    ('RIGHTPADDING',(0,0), (-1,-1), 6),
])

def rule():
    return HRFlowable(width="100%", thickness=1, color=MC_RED,
                      spaceAfter=8, spaceBefore=4)

def val_table(ST, rows):
    """Value comparison table: Değer / Eski Tanım / Yeni Tanım / Durum"""
    cw = [28*mm, 68*mm, 68*mm, 30*mm]
    header = [Paragraph(h, ST['th']) for h in
              ["Değer", "Eski Tanım", "Yeni Tanım (26.Q4)", "Durum"]]
    data = [header]
    for val, old, new, status in rows:
        sc = {"YENİ": HexColor("#27AE60"), "RENAME": HexColor("#E67E22")}.get(status, colors.white)
        sp = Paragraph(f" {status} " if status != "—" else "—",
                       PS('sp', fontName=B, fontSize=8, leading=11,
                          textColor=colors.white if status != "—" else MID,
                          backColor=sc if status != "—" else colors.white,
                          alignment=TA_CENTER))
        data.append([Paragraph(val, ST['tcc']), Paragraph(old, ST['tc']),
                     Paragraph(new, ST['tc']), sp])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def msg_table(ST, rows, cw):
    """Mesaj tipi tablosu: Mesaj Tipi / MTI (Açıklama kolonu YOK)"""
    data = [[Paragraph(h, ST['th']) for h in rows[0]]]
    for r in rows[1:]:
        data.append([Paragraph(r[0], ST['tc']), Paragraph(r[1], ST['tcc'])])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def two_col_table(ST, rows, cw, headers):
    """Generic 2-col table"""
    data = [[Paragraph(h, ST['th']) for h in headers]]
    for r in rows:
        data.append([Paragraph(c, ST['tc']) for c in r])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

# ── Build ──────────────────────────────────────────────────────────────────────
def build_pdf(out):
    ST = build_styles()

    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=22*mm, rightMargin=22*mm,
        topMargin=20*mm, bottomMargin=18*mm,
        title="GLB 13373.1 - Transit Transaction Type Indicators",
        author="Onur Karakaş")

    doc.addPageTemplates([
        PageTemplate(id='Cover',   frames=[Frame(0,0,W,H,leftPadding=0,rightPadding=0,
                                                  topPadding=0,bottomPadding=0)],
                     onPage=draw_cover),
        PageTemplate(id='Content', frames=[Frame(22*mm,14*mm,W-44*mm,H-28*mm,
                                                  leftPadding=0,rightPadding=0,
                                                  topPadding=0,bottomPadding=0)],
                     onPage=draw_footer),
    ])

    story = []

    # ── KAPAK ──────────────────────────────────────────────────────────────────
    def CP(txt, fn, fs, ld, col, sa=4, ind=23*mm):
        return Paragraph(txt, PS('_', fontName=fn, fontSize=fs, leading=ld,
                                  textColor=col, leftIndent=ind, spaceAfter=sa))

    story.append(Spacer(1, 28*mm))
    story.append(CP("GLB 13373.1", B, 14, 18, MC_RED, sa=6))
    story.append(CP("Introducing Transit\nTransaction Type\nIndicators",
                    B, 25, 31, colors.white, sa=8))
    story.append(CP("Mastercard Switching Release Announcement — 26.Q4",
                    R, 11, 15, HexColor("#FFAAAA"), sa=16))
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width="75%", thickness=0.5,
                             color=HexColor("#555555"), spaceAfter=10))

    ml = PS('ml', fontName=B, fontSize=8, textColor=HexColor("#AAAAAA"), leading=11)
    mv = PS('mv', fontName=R, fontSize=10, textColor=colors.white, leading=14, spaceAfter=4)

    meta = [
        ["AUDIENCE",      "Acquirer, Issuer, Processor, Network Enablement Partner"],
        ["SİSTEM",        "Dual Message Authorization System  •  Dual Message Clearing System"],
        ["RELEASE",       "26.Q4"],
        ["BÖLGE",         "Global"],
        ["YAYIM TARİHİ",  "21 Nisan 2026"],
        ["EFEKTİF TARİH", "23 Ekim 2026"],
    ]
    meta_tbl = Table([[Paragraph(r[0], ml), Paragraph(r[1], mv)] for r in meta],
                     colWidths=[38*mm, 110*mm])
    meta_tbl.setStyle(TableStyle([
        ('VALIGN',       (0,0),(-1,-1),'TOP'),
        ('TOPPADDING',   (0,0),(-1,-1),5),
        ('BOTTOMPADDING',(0,0),(-1,-1),2),
        ('LEFTPADDING',  (0,0),(-1,-1),0),
        ('RIGHTPADDING', (0,0),(-1,-1),0),
        ('LINEBELOW',    (0,0),(-1,-2),0.3,HexColor("#444444")),
    ]))
    story.append(Table([[meta_tbl]], colWidths=[W-44*mm],
                       style=TableStyle([('LEFTPADDING',(0,0),(-1,-1),23*mm),
                                         ('RIGHTPADDING',(0,0),(-1,-1),0),
                                         ('TOPPADDING',(0,0),(-1,-1),0),
                                         ('BOTTOMPADDING',(0,0),(-1,-1),0)])))
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width="75%", thickness=0.5,
                             color=HexColor("#555555"), spaceAfter=8))
    story.append(CP("Hazırlayan: Onur Karakaş", BI, 9, 13, HexColor("#CCCCCC"), sa=4))
    story.append(CP("Bu belge, GLB 13373.1 bülteninin Türkçe teknik özetidir.",
                    R, 8, 12, HexColor("#777777")))

    story.append(NextPageTemplate('Content'))
    story.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════════
    # 1. TEKNİK DEĞİŞİKLİK ÖZETİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("1. Teknik Değişiklik Özeti", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard, transit işlemlerinde kullanılan <b>DE48.SE64.SF1 "
        "(Transit Transaction Type Indicator)</b> alanına <b>2 yeni değer eklemekte</b> ve "
        "mevcut bir değeri yeniden isimlendirmektedir. Bu değişiklik; gerçek zamanlı ve "
        "ertelenmiş (deferred) transit yetkilendirme işlemleri ile PAYG (Pay-As-You-Go) "
        "aggregated işlemlerin net olarak birbirinden ayırt edilmesini sağlamak amacıyla "
        "yapılmaktadır.", ST['body']))

    story.append(Paragraph("Mastercard'ın Hedefi", ST['bold']))
    story.append(Paragraph(
        "Mevcut durumda <b>Value 02 (Real-time Authorized)</b> etiketi; hem retail-like hem de "
        "aggregated akışlar için kullanılmakta, bu durum işlem tipinin net tanımlanmasını "
        "engellemektedir. Yeni yapıyla birlikte her transit işlem tipi kendi benzersiz "
        "değeriyle tanımlanacak; daha doğru işlem yönetimi, risk değerlendirmesi ve "
        "raporlama mümkün olacaktır.", ST['body']))

    story.append(Paragraph("Bankamızdan Beklenenler", ST['bold']))
    story.append(Paragraph(
        "• <b>Zorunlu (Mandated):</b> Value <b>09</b> ve Value <b>10</b>'u desteklemek — "
        "hem Acquirer hem Issuer rolünde.", ST['bullet']))
    story.append(Paragraph(
        "• <b>Önerilen (Should):</b> Yeniden adlandırılan Value <b>02</b>'ye uyum sağlamak.",
        ST['bullet']))
    story.append(Paragraph(
        "• Efektif tarihten önce BKM ile test edilmesi gerekmektedir. "
        "Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.", ST['bullet']))
    story.append(Spacer(1, 6))

    # ═══════════════════════════════════════════════════════════════════
    # 2. OTORİZASYON ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("2. Otorizasyon Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Transit işlemlerde otorizasyon iki temel yöntemle gerçekleşmektedir:", ST['body']))
    story.append(Paragraph(
        "• <b>Deferred (Ertelenmiş) Otorizasyon:</b> Kart, kapıda yerel etkileşim sırasında "
        "çip tarafından offline onaylanır. Online otorizasyon yanıtı kapı geçişini etkilemez.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>Real-time (Gerçek Zamanlı) Otorizasyon:</b> Yolcunun geçişine yalnızca başarılı "
        "online onayın ardından izin verilir. Hızlı ağ bağlantısı gerektirir.", ST['bullet']))
    story.append(Spacer(1, 6))

    story.append(Paragraph("DE48.SE64.SF1 — Bültende Değişen Değerler", ST['bold']))
    story.append(Spacer(1, 3))
    story.append(val_table(ST, [
        ("02", "Real-time Authorized",  "Deferred Retail-like",             "RENAME"),
        ("09", "—",                     "Real-time Authorized Retail-like",  "YENİ"),
        ("10", "—",                     "Real-time Authorized Aggregated",   "YENİ"),
    ]))
    story.append(Paragraph(
        "Kaynak: DMAS Spec (26.Q2) & GLB 13373.1 Bülteni karşılaştırması", ST['caption']))

    story.append(Paragraph("Etkilenen Mesaj Tipleri", ST['bold']))
    story.append(msg_table(ST, [
        ["Mesaj Tipi", "MTI"],
        ["Authorization Request",                        "0100"],
        ["Authorization Advice (acquirer-generated)",    "0120"],
        ["Authorization Advice (system-generated)",      "0120"],
    ], [130*mm, 40*mm]))
    story.append(Spacer(1, 8))

    # ═══════════════════════════════════════════════════════════════════
    # 3. ACQUİRER ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("3. Acquirer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Bankamız Acquirer rolünde; terminali sağladığımız ve işlemi BKM üzerinden "
        "Mastercard'a yönlendirdiğimiz durumlarda <b>DE48.SE64.SF1</b> alanını doğru "
        "değerle göndermekten sorumluyuz.", ST['body']))
    story.append(Paragraph(
        "• <b>Zorunlu:</b> Value <b>09 (Real-time Authorized Retail-like)</b> — gerçek zamanlı "
        "online onaylı, retail benzeri transit işlemlerde 0100 mesajında gönderilmelidir.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>Zorunlu:</b> Value <b>10 (Real-time Authorized Aggregated)</b> — gerçek zamanlı "
        "online onaylı, PAYG (aggregated) transit işlemlerde 0100 mesajında gönderilmelidir.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>Önerilen:</b> Value 02'nin yeni adı <b>Deferred Retail-like</b> olarak "
        "sistemlerde güncellenmelidir (mevcut işlem akışı değişmeyecektir).", ST['bullet']))
    story.append(Paragraph(
        "• <b>DE48.SE64.SF1</b> transit işlemlerde <b>mandatory</b> alan olduğundan "
        "eksik veya hatalı gönderim mesaj reddine (DE39=30) yol açabilir.", ST['bullet']))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Spec Notu:</b> Mevcut DMAS Spec (26.Q2) henüz Value 09 ve 10'u içermemektedir. "
        "Bu değerler spec'e 26.Q4 ile birlikte eklenecektir. Geliştirme ekipleri bu bülteni "
        "referans alarak implementasyona başlayabilir.", ST['note_blue']))

    # ═══════════════════════════════════════════════════════════════════
    # 4. ISSUER ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("4. Issuer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Bankamız Issuer rolünde; BKM üzerinden gelen 0100 mesajındaki "
        "<b>DE48.SE64.SF1</b> değerini doğru şekilde parse edip işlem tipini "
        "sınıflandırmalıyız. Bu ayrım risk motoru kararları, kart program kuralları "
        "ve fraud analizi açısından kritik önem taşımaktadır.", ST['body']))
    story.append(Paragraph(
        "• Value <b>09</b> geldiğinde: Gerçek zamanlı onaylı, retail benzeri transit işlem. "
        "Standart online otorizasyon mantığı uygulanır.", ST['bullet']))
    story.append(Paragraph(
        "• Value <b>10</b> geldiğinde: Gerçek zamanlı onaylı, aggregated (PAYG) transit işlem. "
        "Tutar, yolculuk süresi sonunda toplu olarak uygulanmış olabilir.", ST['bullet']))
    story.append(Paragraph(
        "• Value <b>02</b> hâlâ gelebilir: Deferred retail-like transit işlemler için "
        "Value 02 kullanılmaya devam edecektir. Yeni isimle doğru eşleştirme yapılmalıdır.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>Fraud/Risk motoru:</b> Real-time (09/10) ile Deferred (02) ayrımı farklı "
        "risk profili doğurabilir. Risk ekipleri bu ayrımı kural setlerine yansıtmayı "
        "değerlendirmelidir.", ST['bullet']))

    # ═══════════════════════════════════════════════════════════════════
    # 5. CLEARİNG ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("5. Clearing Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Clearing tarafında transit işlem tipi bilgisi <b>PDS0210.SF1 "
        "(Transit Transaction Type Indicator)</b> alanı üzerinden taşınmaktadır. "
        "Aynı değer seti otorizasyon tarafıyla paralel şekilde güncellenmektedir.",
        ST['body']))
    story.append(Paragraph("Etkilenen Clearing Mesajları", ST['bold']))
    story.append(msg_table(ST, [
        ["Mesaj Tipi", "MTI"],
        ["First Presentment",      "1240"],
        ["First Chargeback",       "1442"],
        ["Arbitration Chargeback", "1442"],
        ["Second Presentment",     "1240"],
    ], [130*mm, 40*mm]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "• <b>PDS0210.SF1</b>'de Value 09 ve 10 desteklenmelidir.", ST['bullet']))
    story.append(Paragraph(
        "• Value 02, clearing tarafında da <b>Deferred Retail-like</b> olarak "
        "yeniden adlandırılmaktadır.", ST['bullet']))
    story.append(Paragraph(
        "• Clearing Transaction Investigator aracı güncellenecektir; dispute ve "
        "reconciliation süreçlerinde yeni değerlerin doğru görünmesi sağlanacaktır.",
        ST['bullet']))

    # ═══════════════════════════════════════════════════════════════════
    # 6. TEST GEREKSİNİMLERİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("6. Test Gereksinimleri", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard bu bülten kapsamındaki değişiklikler için test yapılmasını önermektedir. "
        "Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. "
        "Efektif tarih olan <b>23 Ekim 2026</b> öncesinde tamamlanmalıdır.", ST['body']))

    # Acquirer testi
    story.append(Paragraph("6.1 Acquirer Rolü — Test Senaryoları", ST['h2']))
    story.append(Paragraph("Kontrol edilecek noktalar:", ST['bold']))

    acq_rows = [
        ["Test Konusu", "Kontrol Yöntemi"],
        ["0100 mesajında DE48.SE64.SF1 Value 09 veya 10 doğru gönderiliyor mu?",
         "BKM'ye gönderdiğimiz 0100 mesajının hatasız olduğu, 09 veya 10 değerlerinin "
         "doğru alanda doğru şekilde gönderildiği MAS simülatör üzerinden kontrol edilir."],
        ["Value 02'nin yeni tanımıyla uyumlu gönderim yapılıyor mu?",
         "Eğer 02 değeri gönderdiğimiz bir durum varsa bankamızın ilgili birimlerinden "
         "bu değerin doğru anlamıyla kullanıldığı teyit edilir."],
    ]
    story.append(two_col_table(ST, acq_rows[1:], [95*mm, 75*mm], acq_rows[0]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Not:</b> MAS Simülatörü default olarak onay döner. Ret senaryosu (örn. DE39=51) "
        "test edilmek istenirse BKM test mühendislerinden ilgili senaryoyu Run etmeleri "
        "istenir.", ST['note_grn']))

    # Issuer testi
    story.append(Paragraph("6.2 Issuer Rolü — Test Senaryoları", ST['h2']))
    story.append(Paragraph("Kontrol edilecek noktalar:", ST['bold']))

    iss_rows = [
        ["Test Konusu", "Kontrol Yöntemi"],
        ["BKM aracılığıyla MAS simülatörden 0100'de DE48.SE64.SF1 Value 09 veya 10 "
         "geldiğinde mesajı doğru parse ediyor muyuz? Başarılı bir 0110 mesajı "
         "üretiyor muyuz?",
         "BKM'ye gönderdiğimiz 0110 mesajının MAS simülatörde doğru göründüğü "
         "ve herhangi bir hata almadığı kontrol edilir."],
    ]
    story.append(two_col_table(ST, iss_rows[1:], [95*mm, 75*mm], iss_rows[0]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Not:</b> Issuer testinde işlemi biz başlatmayız; BKM test mühendisleri MAS "
        "simülatörden gönderir. Senaryo bazlı testler (farklı Value değerleri, ret yanıtları) "
        "için senaryonun BKM tarafında hazırlanması gerekir.", ST['note_org']))

    # ── Footer ─────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "İlgili Dokümanlar: Mastercard Global Transit Implementation Guide  •  "
        "DMAS Guide  •  DMCS Guide", ST['ref']))

    doc.build(story)
    print("PDF oluşturuldu:", out)

if __name__ == "__main__":
    build_pdf("/mnt/user-data/outputs/GLB_13373_1_Ozet_v2.pdf")
