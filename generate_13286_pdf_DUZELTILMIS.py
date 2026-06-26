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

MC_RED=HexColor("#EB001B"); MC_ORANGE=HexColor("#F79E1B")
DARK=HexColor("#1A1A1A"); MID=HexColor("#4A4A4A")
LIGHT=HexColor("#F5F5F5"); BORDER=HexColor("#D0D0D0")
TH_BG=HexColor("#2C2C2C"); SOFT_BLUE=HexColor("#F0F4FF")
SOFT_GREEN=HexColor("#F0FFF4"); SOFT_ORANGE=HexColor("#FFF8F0")
W, H = A4

def PS(name, **kw): return ParagraphStyle(name, **kw)

def build_styles():
    d = {}
    d['h1']       = PS('h1', fontName=B, fontSize=13, leading=17, textColor=DARK, spaceBefore=14, spaceAfter=6)
    d['h2']       = PS('h2', fontName=B, fontSize=10.5, leading=14, textColor=DARK, spaceBefore=8, spaceAfter=4)
    d['body']     = PS('body', fontName=R, fontSize=9.5, leading=14, textColor=MID, alignment=TA_JUSTIFY, spaceAfter=5)
    d['bold']     = PS('bold', fontName=B, fontSize=9.5, leading=14, textColor=DARK, spaceAfter=4)
    d['bullet']   = PS('bullet', fontName=R, fontSize=9.5, leading=14, textColor=MID, leftIndent=14, spaceAfter=3)
    d['th']       = PS('th', fontName=B, fontSize=9, leading=12, textColor=colors.white, alignment=TA_CENTER)
    d['tc']       = PS('tc', fontName=R, fontSize=9, leading=12, textColor=DARK, alignment=TA_LEFT)
    d['tcc']      = PS('tcc', fontName=R, fontSize=9, leading=12, textColor=DARK, alignment=TA_CENTER)
    d['caption']  = PS('caption', fontName=I, fontSize=8, leading=11, textColor=HexColor("#888888"), alignment=TA_CENTER, spaceAfter=8)
    d['note_blue']= PS('note_blue', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_BLUE, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['note_grn'] = PS('note_grn', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_GREEN, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['note_org'] = PS('note_org', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_ORANGE, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['ref']      = PS('ref', fontName=I, fontSize=8, textColor=HexColor("#888888"), alignment=TA_CENTER)
    return d

def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(HexColor("#1A1A1A")); canvas.rect(0,0,W,H,fill=1,stroke=0)
    canvas.setFillColor(MC_RED); canvas.rect(0,H-8*mm,W,8*mm,fill=1,stroke=0)
    canvas.setFillColor(MC_ORANGE); canvas.rect(0,H-11*mm,W,3*mm,fill=1,stroke=0)
    canvas.setFillColor(HexColor("#EB001B")); canvas.setFillAlpha(0.12)
    canvas.circle(W-30*mm,38*mm,55*mm,fill=1,stroke=0)
    canvas.setFillColor(HexColor("#F79E1B")); canvas.setFillAlpha(0.08)
    canvas.circle(W-5*mm,33*mm,55*mm,fill=1,stroke=0)
    canvas.setFillAlpha(1.0)
    canvas.setFillColor(MC_RED); canvas.rect(18*mm,55*mm,2,H-85*mm,fill=1,stroke=0)
    canvas.restoreState()

def draw_footer(canvas, doc, bulletin):
    canvas.saveState()
    canvas.setFillColor(BORDER); canvas.rect(0,0,W,10*mm,fill=1,stroke=0)
    canvas.setFont(R, 7); canvas.setFillColor(HexColor("#888888"))
    canvas.drawCentredString(W/2, 3.5*mm, f"{bulletin}  |  Hazırlayan: Onur Karakaş")
    canvas.drawRightString(W-15*mm, 3.5*mm, f"Sayfa {doc.page - 1}")
    canvas.restoreState()

BASE_TS = TableStyle([
    ('BACKGROUND',(0,0),(-1,0),TH_BG),
    ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),
    ('GRID',(0,0),(-1,-1),0.4,BORDER),
    ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
    ('TOPPADDING',(0,0),(-1,-1),5),
    ('BOTTOMPADDING',(0,0),(-1,-1),5),
    ('LEFTPADDING',(0,0),(-1,-1),6),
    ('RIGHTPADDING',(0,0),(-1,-1),6),
])

def rule(): return HRFlowable(width="100%", thickness=1, color=MC_RED, spaceAfter=8, spaceBefore=4)

def simple_table(ST, headers, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in headers]]
    for r in rows: data.append([Paragraph(c, ST['tc']) for c in r])
    t = Table(data, colWidths=cw); t.setStyle(BASE_TS); return t

def msg_table(ST, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in rows[0]]]
    for r in rows[1:]: data.append([Paragraph(r[0], ST['tc']), Paragraph(r[1], ST['tcc'])])
    t = Table(data, colWidths=cw); t.setStyle(BASE_TS); return t

def test_table(ST, rows, cw):
    data = [[Paragraph("Test Konusu", ST['th'])]]
    for r in rows: data.append([Paragraph(r, ST['tc'])])
    t = Table(data, colWidths=cw); t.setStyle(BASE_TS); return t

def build_cover(story, bulletin_no, title, subtitle, meta):
    def CP(txt, fn, fs, ld, col, sa=4, ind=23*mm):
        return Paragraph(txt, PS('_', fontName=fn, fontSize=fs, leading=ld, textColor=col, leftIndent=ind, spaceAfter=sa))
    story.append(Spacer(1, 28*mm))
    story.append(CP(bulletin_no, B, 14, 18, MC_RED, sa=6))
    story.append(CP(title, B, 21, 27, colors.white, sa=8))
    story.append(CP(subtitle, R, 11, 15, HexColor("#FFAAAA"), sa=16))
    story.append(Spacer(1, 8*mm))
    story.append(HRFlowable(width="75%", thickness=0.5, color=HexColor("#555555"), spaceAfter=10))
    ml = PS('ml', fontName=B, fontSize=8, textColor=HexColor("#AAAAAA"), leading=11)
    mv = PS('mv', fontName=R, fontSize=10, textColor=colors.white, leading=14, spaceAfter=4)
    meta_tbl = Table([[Paragraph(r[0], ml), Paragraph(r[1], mv)] for r in meta], colWidths=[38*mm, 110*mm])
    meta_tbl.setStyle(TableStyle([
        ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),
        ('BOTTOMPADDING',(0,0),(-1,-1),2),('LEFTPADDING',(0,0),(-1,-1),0),
        ('RIGHTPADDING',(0,0),(-1,-1),0),('LINEBELOW',(0,0),(-1,-2),0.3,HexColor("#444444")),
    ]))
    story.append(Table([[meta_tbl]], colWidths=[W-44*mm],
        style=TableStyle([('LEFTPADDING',(0,0),(-1,-1),23*mm),('RIGHTPADDING',(0,0),(-1,-1),0),
                          ('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)])))
    story.append(Spacer(1, 10*mm))
    story.append(HRFlowable(width="75%", thickness=0.5, color=HexColor("#555555"), spaceAfter=8))
    story.append(CP("Hazırlayan: Onur Karakaş", BI, 9, 13, HexColor("#CCCCCC"), sa=4))
    story.append(CP("Bu belge, ilgili bültenin Türkçe teknik özetidir.", R, 8, 12, HexColor("#777777")))

# ══════════════════════════════════════════════════════════════════════
# GLB 13286.2
# ══════════════════════════════════════════════════════════════════════
def build_13286(out):
    ST = build_styles()
    BULLETIN = "GLB 13286.2 — Advancing Authorization Processing Through Marketplace Services"

    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=22*mm, rightMargin=22*mm, topMargin=20*mm, bottomMargin=18*mm,
        title="GLB 13286.2", author="Onur Karakaş")
    doc.addPageTemplates([
        PageTemplate(id='Cover', frames=[Frame(0,0,W,H,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)], onPage=draw_cover),
        PageTemplate(id='Content', frames=[Frame(22*mm,14*mm,W-44*mm,H-28*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],
                     onPage=lambda c,d: draw_footer(c,d,BULLETIN)),
    ])

    story = []
    build_cover(story, "GLB 13286.2",
        "Advancing Authorization\nProcessing Through\nMarketplace Services",
        "Mastercard Switching Release Announcement — 26.Q4",
        [
            ["AUDIENCE",      "Issuer, Processor, Network Enablement Partner"],
            ["SİSTEM",        "Dual Message Authorization System"],
            ["RELEASE",       "26.Q4"],
            ["BÖLGE",         "Global"],
            ["YAYIM TARİHİ",  "16 Haziran 2026"],
            ["EFEKTİF TARİH", "10 Kasım 2026"],
        ])
    story.append(NextPageTemplate('Content'))
    story.append(PageBreak())

    # 1. TEKNİK DEĞİŞİKLİK ÖZETİ
    story.append(Paragraph("1. Teknik Değişiklik Özeti", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard, otorizasyon akışına harici servis entegrasyonu (Marketplace Services) "
        "eklemektedir. Bu yenilik; işlem sırasında Mastercard'ın üçüncü taraf servislere "
        "güvenli çağrı yapmasına ve bu servislerin yanıtlarını otorizasyon sürecine dahil "
        "etmesine olanak tanır. Geleneksel akışta 0100 mesajı doğrudan Issuer'a iletilirken, "
        "yeni yapıda Issuer'a ulaşmadan önce harici bir servis katmanı devreye girebilmektedir.",
        ST['body']))
    story.append(Paragraph(
        "Bu bülten yalnızca <b>Issuer</b>'ı kapsamaktadır ve katılım <b>opsiyoneldir (Optional)</b>. "
        "Bankamız bu servise katılmak isterse ilgili alanları desteklemesi gerekmektedir.",
        ST['body']))
    story.append(Paragraph("Bankamızdan Beklenenler", ST['bold']))
    story.append(Paragraph(
        "• <b>Opsiyonel (Optional):</b> Bu bültendeki değişiklikler zorunlu değildir. "
        "Marketplace Services'e katılım tercihine bağlıdır.", ST['bullet']))
    story.append(Paragraph(
        "• Katılım durumunda <b>DE48.SE71</b>'deki yeni değer ve <b>DE119.SE011</b> "
        "alanlarının desteklenmesi gerekmektedir.", ST['bullet']))
    story.append(Paragraph(
        "• Efektif tarih: <b>10 Kasım 2026 (26.Q4)</b>.", ST['bullet']))
    story.append(Spacer(1, 6))

    # 2. OTORİZASYON ETKİSİ
    story.append(Paragraph("2. Otorizasyon Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Bu bülten kapsamında Dual Message Authorization System'de iki alanda değişiklik "
        "yapılmaktadır: mevcut <b>DE48.SE71</b>'e yeni bir değer eklenmekte ve "
        "<b>DE119</b>'a yeni bir subelement tanımlanmaktadır.",
        ST['body']))

    # DE 48 SE 71
    story.append(KeepTogether([
        Paragraph("DE48.SE71 — On-behalf Services (OBS)", ST['h2']),
        Paragraph(
            "Harici servis sonuçlarını Issuer'a bildiren bu alan, bu bültenle "
            "<b>Value 40 (External Service)</b> değerini kazanmaktadır. "
            "SE71, bir işlem için en fazla 10 servisi destekleyebilmektedir.",
            ST['body']),
        simple_table(ST,
            ["SF1 — OB Service", "SF2 — OB Result 1", "Açıklama"],
            [
                ["40 (External Service)", "C", "Complete — Servis başarıyla tamamlandı"],
                ["40 (External Service)", "U", "Unable to process — Servis işleyemedi"],
            ],
            [55*mm, 25*mm, 89*mm]),
    ]))
    story.append(Spacer(1, 8))

    # DE 119
    story.append(KeepTogether([
        Paragraph("DE119 — Additional Data: Private Use 2", ST['h2']),
        Paragraph(
            "<b>DE119 (Additional Data: Private Use 2)</b>, Spec'te <b>zaten tanımlı</b>, "
            "genel amaçlı bir container'dır (ans…999; LLLVAR; subelement ID aralığı "
            "001–999). Bu bültenle yeni tanımlanan, DE119'un kendisi değil; onun altındaki "
            "<b>subelement 011 (External Service Data)</b>'dir.",
            ST['body']),
        Paragraph(
            "<b>Mastercard Spec Notu:</b> DE119, DMAS Spec'inde mevcut bir container "
            "olarak yer alır (subelement ID aralığı 001–999). Spec ayrıca müşterilerin "
            "duyurulmamış yeni DE119 subelement'lerini bile hata üretmeden işleyebilmesini "
            "zorunlu kılar. Dolayısıyla DE119 desteği sistemde halihazırda bulunmalıdır; "
            "bu bültenin getirdiği gerçek değişiklik yalnızca yeni <b>subelement 011</b>'in "
            "eklenmesidir. (Attribute tablosundaki “Subelements: 19” ifadesi bir üst sınır "
            "değil, o an tanımlı subelement sayısıdır.)",
            ST['note_blue']),
    ]))

    story.append(KeepTogether([
        Paragraph("DE119.SE011 — External Service Data", ST['h2']),
        Paragraph(
            "Harici servis sağlayıcısının yanıt verilerini içeren yeni subelementtir. "
            "ans…131; LLLVAR formatında, 2 subfield içermektedir.",
            ST['body']),
        Paragraph("Uygulandığı Mesajlar", ST['bold']),
        msg_table(ST, [
            ["Mesaj Tipi", "MTI"],
            ["Authorization Request",                   "0100"],
            ["Authorization Advice (system-generated)", "0120"],
        ], [130*mm, 40*mm]),
    ]))
    story.append(Spacer(1, 6))

    story.append(KeepTogether([
        Paragraph("DE119.SE011.SF001 — External Service ID", ST['h2']),
        Paragraph(
            "Harici servisin kimlik değerini taşır. n…020; LLLVAR formatındadır. "
            "LLL uzunluk alanı 2'nin katı olmalıdır (max 20).",
            ST['body']),
        simple_table(ST,
            ["Value", "Service Indicator"],
            [["01", "Compliance Service"]],
            [25*mm, 144*mm]),
    ]))
    story.append(Spacer(1, 6))

    story.append(KeepTogether([
        Paragraph("DE119.SE011.SF002 — External Service Response Data 1", ST['h2']),
        Paragraph(
            "Harici servis sağlayıcısının yanıt verisini içerir. ans…99; LLLVAR formatındadır. "
            "Bu alan yalnızca <b>SF001 = 01</b> (Compliance Service) olduğunda geçerlidir. "
            "Değerler harici servis sağlayıcısı tarafından tanımlanmaktadır.",
            ST['body']),
    ]))

    # 3. ISSUER ETKİSİ
    story.append(Paragraph("3. Issuer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Issuer olarak bankamız, Marketplace Services'e katılım kararı verirse "
        "0100 mesajında gelen yeni alanları doğru şekilde parse edip işlemelidir.",
        ST['body']))
    story.append(Paragraph(
        "• Gelen <b>DE48.SE71</b>'de Value <b>40</b> görüldüğünde harici servis "
        "sonucunun (C veya U) doğru şekilde değerlendirilmesi gerekmektedir.",
        ST['bullet']))
    story.append(Paragraph(
        "• <b>DE119.SE011.SF001 = 01</b> (Compliance Service) olduğunda "
        "<b>SF002</b>'deki harici servis yanıt verisinin okunması ve işlenmesi "
        "gerekmektedir.", ST['bullet']))
    story.append(Paragraph(
        "• <b>DE119</b> zaten mevcut bir container'dır; bu bültende yeni olan "
        "<b>subelement 011 (External Service Data)</b>'dir. Spec gereği sistemler "
        "duyurulmamış DE119 subelement'lerini bile hata üretmeden işleyebilmelidir; "
        "bu nedenle asıl doğrulama, yeni subelement 011'in doğru parse edilip "
        "işlenmesidir.", ST['bullet']))
    story.append(Paragraph(
        "• Katılım opsiyonel olduğundan, katılmayan Issuer'ların bu alanları "
        "almaması beklenir; ancak sistemlerin bilinmeyen alanları hata üretmeden "
        "geçebilmesi önerilmektedir.", ST['bullet']))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Not:</b> Bu bülten yalnızca Dual Message Authorization System'i etkilemektedir. "
        "Clearing tarafında herhangi bir değişiklik bulunmamaktadır.",
        ST['note_blue']))

    # 4. TEST GEREKSİNİMLERİ
    story.append(Paragraph("4. Test Gereksinimleri", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard bu bülten kapsamındaki değişiklikler için test yapılmasını önermektedir. "
        "Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. "
        "Efektif tarih olan <b>10 Kasım 2026</b> öncesinde tamamlanmalıdır.", ST['body']))
    story.append(Paragraph(
        "<b>Not:</b> Bu bülten opsiyonel olduğundan test yükümlülüğü yalnızca "
        "Marketplace Services'e katılmayı planlayan bankamız için geçerlidir.",
        ST['note_org']))

    story.append(KeepTogether([
        Paragraph("4.1 Issuer Rolü — Test Senaryoları", ST['h2']),
        Paragraph("Kontrol edilecek noktalar:", ST['bold']),
        test_table(ST, [
            "BKM aracılığıyla MAS simülatörden gelen 0100'de DE48.SE71 Value 40 "
            "doğru parse ediliyor mu? SF2'deki C ve U sonuçları doğru işleniyor mu?",
            "DE119.SE011.SF001 = 01 (Compliance Service) geldiğinde SF002'deki "
            "yanıt verisi hatasız okunuyor mu? Başarılı bir 0110 üretiyor muyuz?",
            "DE119 mevcut bir container olduğundan, asıl doğrulama yeni subelement 011 "
            "(External Service Data)'in tanınıp hata üretmeden işlendiğidir.",
        ], [169*mm]),
        Spacer(1, 4),
        Paragraph(
            "<b>Not:</b> MAS Simülatörünün default olarak onay dönüyor olması beklenir. "
            "BKM test mühendislerinden 0100 mesajına DE48.SE71 ve DE119.SE011 "
            "alanlarını eklemelerini talep etmek gerekecektir.",
            ST['note_grn']),
    ]))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph("İlgili Dokümanlar: DMAS Guide", ST['ref']))

    doc.build(story)
    print("PDF oluşturuldu:", out)


# ══════════════════════════════════════════════════════════════════════
# GLB 13288.2
# ══════════════════════════════════════════════════════════════════════
def build_13288(out):
    ST = build_styles()
    BULLETIN = "GLB 13288.2 — Introducing Message Reason Codes for Fee Collection"

    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=22*mm, rightMargin=22*mm, topMargin=20*mm, bottomMargin=18*mm,
        title="GLB 13288.2", author="Onur Karakaş")
    doc.addPageTemplates([
        PageTemplate(id='Cover', frames=[Frame(0,0,W,H,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)], onPage=draw_cover),
        PageTemplate(id='Content', frames=[Frame(22*mm,14*mm,W-44*mm,H-28*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],
                     onPage=lambda c,d: draw_footer(c,d,BULLETIN)),
    ])

    story = []
    build_cover(story, "GLB 13288.2",
        "Introducing Message Reason\nCodes for Fee Collection",
        "Mastercard Switching Release Announcement — 26.Q4",
        [
            ["AUDIENCE",      "Acquirer, Issuer, Processor, Network Enablement Partner"],
            ["SİSTEM",        "Dual Message Clearing System"],
            ["RELEASE",       "26.Q4"],
            ["BÖLGE",         "Global"],
            ["YAYIM TARİHİ",  "16 Haziran 2026"],
            ["EFEKTİF TARİH", "23 Ekim 2026"],
        ])
    story.append(NextPageTemplate('Content'))
    story.append(PageBreak())

    # 1. TEKNİK DEĞİŞİKLİK ÖZETİ
    story.append(Paragraph("1. Teknik Değişiklik Özeti", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Mastercard, Dual Message Clearing System'deki <b>Fee Collection (Other)/1740</b> "
        "mesajlarında kullanılan <b>DE25 (Message Reason Code)</b> alanına "
        "<b>10 yeni değer</b> (7640–7649) eklemektedir. Bu değerler, farklı fon transferi "
        "servis kodlarını birbirinden ayırt etmek amacıyla tanımlanmaktadır.",
        ST['body']))
    story.append(Paragraph(
        "Bu bülten yalnızca <b>Dual Message Clearing System</b>'i etkilemektedir. "
        "Authorization tarafında herhangi bir değişiklik bulunmamaktadır.", ST['body']))
    story.append(Paragraph("Bankamızdan Beklenenler", ST['bold']))
    story.append(Paragraph(
        "• <b>Zorunlu (Mandated):</b> Hem Acquirer hem Issuer olarak sistemlerin "
        "yeni DE25 değerlerini (7640–7649) tanıyabilmesi ve işleyebilmesi gerekmektedir.",
        ST['bullet']))
    story.append(Paragraph(
        "• Yeni değerleri içeren 1740 mesajlarını fiilen göndermek veya almak yalnızca "
        "ilgili fee collection kullanım senaryosuna <b>opt-in</b> eden müşteriler için "
        "geçerlidir. Ancak sistemlerin bu değerleri <b>şimdiden tanıması</b> zorunludur.",
        ST['bullet']))
    story.append(Paragraph(
        "• Yeni <b>Error 2688</b> edit kuralı ve <b>IPM MPE</b> güncellemelerinden "
        "haberdar olunmalıdır.", ST['bullet']))
    story.append(Paragraph(
        "• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.", ST['bullet']))
    story.append(Spacer(1, 6))

    # 2. CLEARİNG ETKİSİ — DE25 YENİ DEĞERLER
    story.append(Paragraph("2. Clearing Etkisi — DE25 Yeni Değerler", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "<b>DE25 (Message Reason Code)</b>, Fee Collection (Other)/1740 mesajının "
        "gönderilme nedenini tanımlar. Bu bültenle eklenen 10 yeni değer "
        "<b>Funds Transfer Service Code</b> kategorisinde yer almaktadır.",
        ST['body']))

    story.append(KeepTogether([
        Paragraph("Fee Collection (Other)/1740 — Yeni DE25 Değerleri", ST['bold']),
        Spacer(1, 3),
        simple_table(ST,
            ["DE25 Değeri", "Açıklama", "Geçerlilik"],
            [
                ["7640", "Funds Transfer Service code 1",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7641", "Funds Transfer Service code 2",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7642", "Funds Transfer Service code 3",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7643", "Funds Transfer Service code 4",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7644", "Funds Transfer Service code 5",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7645", "Funds Transfer Service code 6",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7646", "Funds Transfer Service code 7",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7647", "Funds Transfer Service code 8",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7648", "Funds Transfer Service code 9",  "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
                ["7649", "Funds Transfer Service code 10", "Avrupa-dışı ve Avrupa-içi Mastercard mesajları"],
            ],
            [22*mm, 75*mm, 72*mm]),
    ]))
    story.append(Paragraph(
        "Not: Bu değerler Intra/Inter-European Maestro POS, ATM ve Cirrus mesajları için geçerli değildir.",
        ST['caption']))

    story.append(KeepTogether([
        Paragraph("Etkilenen Clearing Mesajları", ST['bold']),
        msg_table(ST, [
            ["Mesaj Tipi", "MTI"],
            ["Fee Collection (Other)", "1740"],
        ], [130*mm, 40*mm]),
    ]))
    story.append(Spacer(1, 6))

    # 3. YENİ EDİT — ERROR 2688
    story.append(Paragraph("3. Yeni Edit — Error 2688", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Bu bültenle birlikte DMCS'e yeni bir edit kuralı eklenmektedir. "
        "Bu kural, belirli DE25 değerlerini yalnızca ilgili programa katılmış "
        "müşterilerin gönderebilmesini sağlamaktadır.",
        ST['body']))

    story.append(KeepTogether([
        simple_table(ST,
            ["Alan", "Error Numarası", "Hata Mesajı", "Kontrol Eden"],
            [["DE25", "2688",
              "MESSAGE REASON CODE/FILE TYPE ID COMBINATION NOT VALID",
              "GCMS"]],
            [25*mm, 30*mm, 85*mm, 29*mm]),
        Spacer(1, 4),
        Paragraph(
            "<b>Edit kapsamı:</b> Fee Collection (Other)/1740 mesajları — "
            "Collection Only, Original ve Reversal mesajları dahildir. "
            "İzin verilmeyen bir DE25 değeriyle 1740 gönderilmesi durumunda "
            "Error 2688 alınacaktır.",
            ST['note_blue']),
    ]))

    # 4. IPM MPE GÜNCELLEMELERİ
    story.append(Paragraph("4. IPM MPE Güncellemeleri", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Aşağıdaki IPM MPE tabloları bu bülten kapsamında güncellenecektir. "
        "Compressed, non-compressed ve optimized versiyonların tamamı etkilenmektedir.",
        ST['body']))

    story.append(KeepTogether([
        simple_table(ST,
            ["IPM MPE Tablosu", "Güncellenen Alan"],
            [
                ["IP0011T1: Expanded MTI/Function/Reason Codes", "Expanded MTI, Function, Reason Code"],
                ["IP0015T1: IPM Error Messages",                 "IPM Error Message Number"],
                ["IP0025T1: Message Reason Codes",              "Message Reason Codes"],
                ["IP0097T1: Message Reason Code Restrictions",  "MTI, Function code, Reason Code"],
            ],
            [95*mm, 74*mm]),
    ]))
    story.append(Spacer(1, 6))

    # 5. ACQUİRER ETKİSİ
    story.append(Paragraph("5. Acquirer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Acquirer olarak bankamız Fee Collection (Other)/1740 mesajı gönderebilecek "
        "konumda olabilir. Bu bülten kapsamında dikkat edilmesi gereken noktalar:",
        ST['body']))
    story.append(Paragraph(
        "• Sistemlerin 7640–7649 değer aralığındaki DE25 kodlarını tanıması ve "
        "hata üretmeden işleyebilmesi gerekmektedir.", ST['bullet']))
    story.append(Paragraph(
        "• Bu değerleri içeren 1740 mesajı gönderimi yalnızca ilgili Mastercard "
        "programına <b>opt-in</b> edilmesi durumunda mümkün olacaktır. "
        "Opt-in yapılmadan gönderilmesi durumunda <b>Error 2688</b> alınacaktır.",
        ST['bullet']))
    story.append(Paragraph(
        "• IPM MPE tablo güncellemelerinin sistem parametrelerine yansıtılması "
        "gerekmektedir.", ST['bullet']))

    # 6. ISSUER ETKİSİ
    story.append(Paragraph("6. Issuer Etkisi", ST['h1']))
    story.append(rule())
    story.append(Paragraph(
        "Issuer olarak bankamız, karşı taraftan gelen Fee Collection (Other)/1740 "
        "mesajlarındaki DE25 değerlerini doğru tanımalı ve işlemelidir:",
        ST['body']))
    story.append(Paragraph(
        "• Sistemlerin 7640–7649 değer aralığındaki DE25 kodlarını tanıması ve "
        "doğru sınıflandırabilmesi gerekmektedir.", ST['bullet']))
    story.append(Paragraph(
        "• Gelen 1740 mesajlarının mevcut clearing ve reconciliation süreçlerine "
        "uyumlu şekilde işlenmesi sağlanmalıdır.", ST['bullet']))
    story.append(Paragraph(
        "• IPM MPE tablo güncellemelerinin sistem parametrelerine yansıtılması "
        "gerekmektedir.", ST['bullet']))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "<b>Not:</b> Bu bülten yalnızca Clearing'i etkilemekte olup Authorization "
        "tarafında herhangi bir değişiklik ve test yükümlülüğü bulunmamaktadır.",
        ST['note_blue']))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=6))
    story.append(Paragraph(
        "İlgili Dokümanlar: DMCS Guide  •  GLB 13351 26.Q4 IPM Mastercard Parameter Extract Table Updates",
        ST['ref']))

    doc.build(story)
    print("PDF oluşturuldu:", out)


if __name__ == "__main__":
    build_13286("/mnt/user-data/outputs/GLB_13286_2_Ozet.pdf")
