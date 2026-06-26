from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, NextPageTemplate, KeepTogether
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV",    FONT_DIR + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B",  FONT_DIR + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I",  FONT_DIR + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", FONT_DIR + "DejaVuSans-BoldOblique.ttf"))
registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

R, B, I, BI = "DV", "DV-B", "DV-I", "DV-BI"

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
    d['tcb']       = PS('tcb', fontName=B, fontSize=9, leading=12,
                         textColor=DARK, alignment=TA_LEFT)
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
        "GLB 13388.1 — Introducing New Values to Digital Commerce Solutions Indicators  |  "
        "Hazırlayan: Onur Karakaş")
    canvas.drawRightString(W - 15*mm, 3.5*mm, f"Sayfa {doc.page - 1}")
    canvas.restoreState()

BASE_TS = TableStyle([
    ('BACKGROUND',    (0,0), (-1,0), TH_BG),
    ('ROWBACKGROUNDS',(0,1), (-1,-1), [colors.white, LIGHT]),
    ('GRID',          (0,0), (-1,-1), 0.4, BORDER),
    ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING',    (0,0), (-1,-1), 5),
    ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ('LEFTPADDING',   (0,0), (-1,-1), 6),
    ('RIGHTPADDING',  (0,0), (-1,-1), 6),
])

def rule():
    return HRFlowable(width="100%", thickness=1, color=MC_RED,
                      spaceAfter=8, spaceBefore=4)

def simple_table(ST, headers, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in headers]]
    for r in rows:
        data.append([Paragraph(c, ST['tc']) for c in r])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def msg_table(ST, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in rows[0]]]
    for r in rows[1:]:
        data.append([Paragraph(r[0], ST['tc']), Paragraph(r[1], ST['tcc'])])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def combo_table(ST, headers, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in headers]]
    for r in rows:
        data.append([Paragraph(r[0], ST['tcb']),
                     Paragraph(r[1], ST['tcc']),
                     Paragraph(r[2], ST['tcc']),
                     Paragraph(r[3], ST['tcc'])])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def test_table(ST, rows, cw):
    """Tek kolonlu test tablosu — sadece Test Konusu"""
    data = [[Paragraph("Test Konusu", ST['th'])]]
    for r in rows:
        data.append([Paragraph(r, ST['tc'])])
    t = Table(data, colWidths=cw)
    t.setStyle(BASE_TS)
    return t

def build_pdf(out):
    ST = build_styles()

    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=22*mm, rightMargin=22*mm,
        topMargin=20*mm, bottomMargin=18*mm,
        title="GLB 13388.1 - Introducing New Values to Digital Commerce Solutions Indicators",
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
    story.append(CP("GLB 13388.1", B, 14, 18, MC_RED, sa=6))
    story.append(CP("Introducing New Values to\nDigital Commerce Solutions\nIndicators",
                    B, 22, 28, colors.white, sa=8))
    story.append(CP("Mastercard Switching Release Announcement — 26.Q4",
                    R, 11, 15, HexColor("#FFAAAA"), sa=16))
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width="75%", thickness=0.5, color=HexColor("#555555"), spaceAfter=10))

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
    story.append(HRFlowable(width="75%", thickness=0.5, color=HexColor("#555555"), spaceAfter=8))
    story.append(CP("Hazırlayan: Onur Karakaş", BI, 9, 13, HexColor("#CCCCCC"), sa=4))
    story.append(CP("Bu belge, GLB 13388.1 bülteninin Türkçe teknik özetidir.",
                    R, 8, 12, HexColor("#777777")))

    story.append(NextPageTemplate('Content'))
    story.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════════
    # 1. TEKNİK DEĞİŞİKLİK ÖZETİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("1. Teknik Değişiklik Özeti", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard, dijital ticaret işlemlerini tanımlamak amacıyla kullanılan "
        "<b>DE48.SE48 (Digital Commerce Solutions Indicators)</b> alanına yeni değerler "
        "eklemektedir. Bu değişiklik kapsamında <b>SF02 (Digital Commerce Program Type)</b> "
        "ve <b>SF03 (Digital Commerce Program Type Details)</b> subfield'larına 3 yeni "
        "program tipi tanımlanmaktadır.", ST['body']))

    story.append(KeepTogether([
        Paragraph("Yeni Dijital Ticaret Program Tipleri", ST['bold']),
        Spacer(1, 3),
        simple_table(ST, ["Program Adı", "Açıklama"], [
            ["Tap to Pay Online\n(Tokenized Credentials)",
             "Kart sahibinin fiziksel kartını cihazına dokunturarak kart bilgisi girmeden "
             "online alışveriş yapmasını sağlar. Merchant PIN talep edebilir ve onay "
             "sonrasında kartı ilerideki kullanımlar için saklayabilir."],
            ["Mastercard Power & Go®",
             "ISO 15118 Plug & Charge tabanlı EV şarj ödeme çözümü. Network tokenization "
             "ve araç bağlantılı sözleşme sertifikası kullanır. Araç prize takıldığında "
             "şarj başlar, ödeme EMVCo SRC EV Open Payments üzerinden otomatik işlenir."],
            ["Tolling",
             "Plaka bağlantılı network token kullanan EMVCo uyumlu geçiş ücreti ödeme "
             "çözümü. Geçiş olayları otomatik kaydedilir ve EMVCo SRC Vehicle Tolling "
             "Open Payments çerçevesinde ödenir."],
        ], [55*mm, 114*mm]),
    ]))
    story.append(Spacer(1, 6))

    story.append(Paragraph("Bankamızdan Beklenenler", ST['bold']))
    story.append(Paragraph(
        "• <b>Zorunlu (Mandated):</b> Hem Acquirer hem Issuer olarak SF02 ve SF03'teki "
        "yeni alfabetik değerleri işleyebilecek şekilde sistemlerin hazır hale getirilmesi.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>Esneklik:</b> Mastercard ileride bu alanlara yeni değerler ekleyebilecektir. "
        "Sistemlerin bilinmeyen değerlere karşı esnek davranabilmesi gerekmektedir.",
        ST['bullet']))
    story.append(Paragraph(
        "• Mevcut <b>DE48.SE48.SF01</b> (Digital Commerce Domain Identifier) desteğinin "
        "korunması zorunludur.", ST['bullet']))
    story.append(Paragraph(
        "• Bu bülten, SF02 ve SF03'te alfabetik değerlerin ilk kez tanımlandığı bültendir. "
        "Sistemlerin bu veri tipini doğru şekilde handle edebildiği doğrulanmalıdır.",
        ST['bullet']))
    story.append(Paragraph(
        "• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.", ST['bullet']))
    story.append(Spacer(1, 6))

    # ═══════════════════════════════════════════════════════════════════
    # 2. YENİ DEĞERLER — DE48.SE48
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("2. Yeni Değerler — DE48.SE48", ST['h1']))
    story.append(rule())

    story.append(KeepTogether([
        Paragraph("SF02 — Digital Commerce Program Type", ST['h2']),
        Paragraph("Dijital ticaret programının tipini tanımlar. "
                  "Bu bültenle eklenen yeni değerler:", ST['body']),
        simple_table(ST, ["Value", "Program Tipi"], [
            ["7", "Tap to Pay Online (Tokenized Credentials)"],
            ["9", "Mastercard Power & Go®"],
            ["B", "Tolling"],
        ], [25*mm, 144*mm]),
    ]))
    story.append(Spacer(1, 8))

    story.append(KeepTogether([
        Paragraph("SF03 — Digital Commerce Program Type Details", ST['h2']),
        Paragraph("Program tipinin alt metodunu tanımlar. SF02 değeriyle birlikte kullanılır:",
                  ST['body']),
        simple_table(ST, ["Value", "Açıklama", "Geçerli SF02"], [
            ["70", "Tap to Pay Online (Tokenized Credentials)", "SF02 = 7"],
            ["90", "Mastercard Power & Go®",                   "SF02 = 9"],
            ["B0", "Tolling",                                  "SF02 = B"],
        ], [20*mm, 110*mm, 39*mm]),
    ]))
    story.append(Spacer(1, 8))

    story.append(KeepTogether([
        Paragraph("DE48.SE48 Alan Kombinasyonu Örnekleri", ST['h2']),
        Paragraph("Aşağıdaki tablo, her program tipi için DE48.SE48 subfield "
                  "kombinasyonlarını göstermektedir:", ST['body']),
        combo_table(ST,
            ["Program", "SF01", "SF02", "SF03"],
            [
                ["Tap to Pay Online (Tokenized Credentials)", "1 (Mastercard)", "7", "70"],
                ["Mastercard Power & Go®",                    "1 (Mastercard)", "9", "90"],
                ["Tolling",                                   "1 (Mastercard)", "B", "B0"],
            ],
            [75*mm, 35*mm, 20*mm, 20*mm]),
        Paragraph("Not: SF04 bu programların hiçbirinde kullanılmamaktadır.", ST['caption']),
    ]))

    # ═══════════════════════════════════════════════════════════════════
    # 3. ACQUİRER ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("3. Acquirer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Acquirer olarak bankamız, yeni değerleri <b>gönderen</b> değil <b>alan</b> taraftadır. "
        "Mastercard bu değerleri otorizasyon yanıt mesajlarına ekleyerek bize iletecektir.",
        ST['body']))
    story.append(Paragraph(
        "• <b>DE48.SE48.SF02</b> ve <b>DE48.SE48.SF03</b> alanlarındaki yeni değerler "
        "aşağıdaki mesajlarda alınacaktır:", ST['bullet']))
    story.append(Spacer(1, 4))
    story.append(KeepTogether([
        msg_table(ST, [
            ["Mesaj Tipi", "MTI"],
            ["Authorization Request Response", "0110"],
        ], [130*mm, 40*mm]),
    ]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "• Sistemlerin <b>alfabetik değerleri</b> (örn. B, B0) doğru şekilde parse "
        "edebildiği doğrulanmalıdır — bu alanda alfabetik değer ilk kez bu bültenle "
        "tanımlanmaktadır.", ST['bullet']))
    story.append(Paragraph(
        "• Mevcut <b>DE48.SE48.SF01</b> (Digital Commerce Domain Identifier) desteği "
        "korunmalıdır.", ST['bullet']))
    story.append(Paragraph(
        "• İleride eklenebilecek bilinmeyen değerlere karşı sistemlerin esnek davranması, "
        "hata üretmemesi gerekmektedir.", ST['bullet']))

    # ═══════════════════════════════════════════════════════════════════
    # 4. ISSUER ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("4. Issuer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Issuer olarak bankamız, BKM aracılığıyla gelen otorizasyon taleplerinde "
        "<b>DE48.SE48.SF02</b> ve <b>DE48.SE48.SF03</b> alanlarındaki yeni değerleri "
        "doğru şekilde parse edip işlemesi gerekmektedir.", ST['body']))
    story.append(Paragraph(
        "• Yeni değerler aşağıdaki mesajlarda alınacaktır:", ST['bullet']))
    story.append(Spacer(1, 4))
    story.append(KeepTogether([
        msg_table(ST, [
            ["Mesaj Tipi", "MTI"],
            ["Authorization Request",                   "0100"],
            ["Authorization Advice (system-generated)", "0120"],
        ], [130*mm, 40*mm]),
    ]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "• <b>Alfabetik değerler</b> (B, B0 gibi) bu alanda ilk kez kullanılmaktadır. "
        "Sistemlerin bu veri tipini handle edebildiği test edilmelidir.", ST['bullet']))
    story.append(Paragraph(
        "• Risk ve fraud kuralları açısından yeni program tipleri değerlendirilmelidir. "
        "Örneğin Tolling ve Power & Go® işlemleri otomatik tetiklenen ödemeler olduğundan "
        "farklı risk profili taşıyabilir.", ST['bullet']))
    story.append(Paragraph(
        "• Mevcut <b>DE48.SE48.SF01</b> desteği korunmalıdır.", ST['bullet']))
    story.append(Paragraph(
        "• İleride eklenebilecek bilinmeyen değerlere karşı sistemlerin esnek davranması "
        "gerekmektedir.", ST['bullet']))

    # ═══════════════════════════════════════════════════════════════════
    # 5. CLEARİNG ETKİSİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("5. Clearing Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Clearing tarafında dijital ticaret program bilgisi <b>PDS0020 "
        "(Digital Commerce Solutions Indicators)</b> alanı üzerinden taşınmaktadır. "
        "SF02 ve SF03'e eklenen yeni değerler clearing mesajlarına da yansımaktadır.",
        ST['body']))
    story.append(KeepTogether([
        Paragraph("Etkilenen Clearing Mesajları", ST['bold']),
        msg_table(ST, [
            ["Mesaj Tipi", "MTI"],
            ["First Presentment", "1240"],
        ], [130*mm, 40*mm]),
    ]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "• <b>PDS0020.SF02</b> ve <b>PDS0020.SF03</b>'teki yeni değerler "
        "otorizasyon tarafıyla paralel şekilde desteklenmelidir.", ST['bullet']))
    story.append(Paragraph(
        "• Clearing Transaction Investigator aracı güncellenecektir.", ST['bullet']))

    # ═══════════════════════════════════════════════════════════════════
    # 6. TEST GEREKSİNİMLERİ
    # ═══════════════════════════════════════════════════════════════════
    story.append(Paragraph("6. Test Gereksinimleri", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard bu bülten kapsamındaki değişiklikler için test yapılmasını önermektedir. "
        "Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. "
        "Efektif tarih olan <b>23 Ekim 2026</b> öncesinde tamamlanmalıdır.", ST['body']))

    story.append(KeepTogether([
        Paragraph("6.1 Acquirer Rolü — Test Senaryoları", ST['h2']),
        Paragraph("Kontrol edilecek noktalar:", ST['bold']),
        test_table(ST, [
            "0110 yanıtında DE48.SE48.SF02 ve SF03 yeni değerleri (7, 9, B / 70, 90, B0) "
            "doğru şekilde parse ediliyor mu?",
            "Alfabetik değer içeren alanlar (örn. B, B0) sistemde hata üretmeden "
            "işlenebiliyor mu?",
        ], [169*mm]),
        Spacer(1, 4),
        Paragraph(
            "<b>Not:</b> MAS Simülatörü default olarak onay dönüyor olması beklenir. Test sırasında 0110 "
            "mesajında DE48.SE48.SF02 ve SF03 alanlarının bulunması için BKM test "
            "mühendisleriyle koordineli çalışılmalıdır.", ST['note_grn']),
    ]))

    story.append(KeepTogether([
        Paragraph("6.2 Issuer Rolü — Test Senaryoları", ST['h2']),
        Paragraph("Kontrol edilecek noktalar:", ST['bold']),
        test_table(ST, [
            "BKM aracılığıyla MAS simülatörden gelen 0100'de DE48.SE48.SF02 ve SF03 "
            "yeni değerleri doğru parse ediliyor mu? Başarılı bir 0110 mesajı "
            "üretiyor muyuz?",
            "Alfabetik değer içeren alanlar (örn. B, B0) sistemde hata üretmeden "
            "işlenebiliyor mu?",
        ], [169*mm]),
        Spacer(1, 4),
        Paragraph(
            "<b>Not:</b> BKM test mühendislerinden 0100 mesajına SF02 ve SF03 alanlarını "
            "her üç program tipi için ayrı ayrı eklemelerini talep etmek gerekebilir.",
            ST['note_org']),
    ]))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "İlgili Dokümanlar: DMAS Guide  •  DMCS Guide  •  "
        "MDES Technical Specifications for Dual and Single Message Systems  •  "
        "MDES Issuer Implementation Guide", ST['ref']))

    doc.build(story)
    print("PDF oluşturuldu:", out)

if __name__ == "__main__":
    build_pdf("/mnt/user-data/outputs/GLB_13388_1_Ozet_v2.pdf")
