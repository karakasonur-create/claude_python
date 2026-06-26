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
TH_BG=HexColor("#2C2C2C")
SOFT_BLUE=HexColor("#F0F4FF"); SOFT_GREEN=HexColor("#F0FFF4")
SOFT_ORANGE=HexColor("#FFF8F0"); SOFT_YELLOW=HexColor("#FFFBE6")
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
    d['tcb']      = PS('tcb', fontName=B, fontSize=9, leading=12, textColor=DARK, alignment=TA_LEFT)
    d['caption']  = PS('caption', fontName=I, fontSize=8, leading=11, textColor=HexColor("#888888"), alignment=TA_CENTER, spaceAfter=8)
    d['nb']       = PS('nb', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_BLUE, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['ng']       = PS('ng', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_GREEN, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['no']       = PS('no', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_ORANGE, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['ny']       = PS('ny', fontName=I, fontSize=8.5, leading=13, textColor=MID, backColor=SOFT_YELLOW, leftIndent=6, rightIndent=6, borderPad=6, spaceAfter=6)
    d['ref']      = PS('ref', fontName=I, fontSize=8, textColor=HexColor("#888888"), alignment=TA_CENTER)
    return d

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

def tbl(ST, headers, rows, cw, center_cols=None):
    data = [[Paragraph(h, ST['th']) for h in headers]]
    for r in rows:
        row = []
        for ci, c in enumerate(r):
            st = ST['tcc'] if (center_cols and ci in center_cols) else ST['tc']
            row.append(Paragraph(c, st))
        data.append(row)
    t = Table(data, colWidths=cw); t.setStyle(BASE_TS); return t

def msg_tbl(ST, rows, cw):
    data = [[Paragraph(h, ST['th']) for h in rows[0]]]
    for r in rows[1:]: data.append([Paragraph(r[0], ST['tc']), Paragraph(r[1], ST['tcc'])])
    t = Table(data, colWidths=cw); t.setStyle(BASE_TS); return t

def test_tbl(ST, rows):
    data = [[Paragraph("Test Konusu", ST['th'])]]
    for r in rows: data.append([Paragraph(r, ST['tc'])])
    t = Table(data, colWidths=[169*mm]); t.setStyle(BASE_TS); return t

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

def make_footer(bulletin):
    def draw_footer(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(BORDER); canvas.rect(0,0,W,10*mm,fill=1,stroke=0)
        canvas.setFont(R,7); canvas.setFillColor(HexColor("#888888"))
        canvas.drawCentredString(W/2,3.5*mm,f"{bulletin}  |  Hazırlayan: Onur Karakaş")
        canvas.drawRightString(W-15*mm,3.5*mm,f"Sayfa {doc.page-1}")
        canvas.restoreState()
    return draw_footer

def make_doc(out, title, footer_fn):
    doc = BaseDocTemplate(out, pagesize=A4,
        leftMargin=22*mm, rightMargin=22*mm, topMargin=20*mm, bottomMargin=18*mm,
        title=title, author="Onur Karakaş")
    doc.addPageTemplates([
        PageTemplate(id='Cover', frames=[Frame(0,0,W,H,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)], onPage=draw_cover),
        PageTemplate(id='Content', frames=[Frame(22*mm,14*mm,W-44*mm,H-28*mm,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)], onPage=footer_fn),
    ])
    return doc

def cover(story, no, title, subtitle, meta):
    def CP(txt,fn,fs,ld,col,sa=4,ind=23*mm):
        return Paragraph(txt, PS('_',fontName=fn,fontSize=fs,leading=ld,textColor=col,leftIndent=ind,spaceAfter=sa))
    story.append(Spacer(1,28*mm))
    story.append(CP(no,B,14,18,MC_RED,sa=6))
    story.append(CP(title,B,20,26,colors.white,sa=8))
    story.append(CP(subtitle,R,11,15,HexColor("#FFAAAA"),sa=16))
    story.append(Spacer(1,8*mm))
    story.append(HRFlowable(width="75%",thickness=0.5,color=HexColor("#555555"),spaceAfter=10))
    ml=PS('ml',fontName=B,fontSize=8,textColor=HexColor("#AAAAAA"),leading=11)
    mv=PS('mv',fontName=R,fontSize=10,textColor=colors.white,leading=14,spaceAfter=4)
    mt=Table([[Paragraph(r[0],ml),Paragraph(r[1],mv)] for r in meta],colWidths=[38*mm,110*mm])
    mt.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),
        ('BOTTOMPADDING',(0,0),(-1,-1),2),('LEFTPADDING',(0,0),(-1,-1),0),
        ('RIGHTPADDING',(0,0),(-1,-1),0),('LINEBELOW',(0,0),(-1,-2),0.3,HexColor("#444444"))]))
    story.append(Table([[mt]],colWidths=[W-44*mm],style=TableStyle([
        ('LEFTPADDING',(0,0),(-1,-1),23*mm),('RIGHTPADDING',(0,0),(-1,-1),0),
        ('TOPPADDING',(0,0),(-1,-1),0),('BOTTOMPADDING',(0,0),(-1,-1),0)])))
    story.append(Spacer(1,10*mm))
    story.append(HRFlowable(width="75%",thickness=0.5,color=HexColor("#555555"),spaceAfter=8))
    story.append(CP("Hazırlayan: Onur Karakaş",BI,9,13,HexColor("#CCCCCC"),sa=4))
    story.append(CP("Bu belge, ilgili bültenin Türkçe teknik özetidir.",R,8,12,HexColor("#777777")))
    story.append(NextPageTemplate('Content')); story.append(PageBreak())

def footer_rule(ST, ref_text):
    return [Spacer(1,10), HRFlowable(width="100%",thickness=0.5,color=BORDER,spaceAfter=6),
            Paragraph(ref_text, ST['ref'])]

# ══════════════════════════════════════════════════════════════════════
# GLB 13114.2
# ══════════════════════════════════════════════════════════════════════
def build_13114(out):
    ST=build_styles()
    BUL="GLB 13114.2 — Introducing Transaction Purpose Values for Select Send Transactions"
    doc=make_doc(out,"GLB 13114.2",make_footer(BUL))
    story=[]
    cover(story,"GLB 13114.2",
        "Introducing Transaction Purpose\nValues for Select Send Transactions",
        "Mastercard Switching Release Announcement — 26.Q4",
        [["AUDIENCE","Acquirer, Issuer, Processor, Network Enablement Partner"],
         ["SİSTEM","Dual Message Authorization System"],
         ["RELEASE","26.Q4"],["BÖLGE","Global"],
         ["YAYIM TARİHİ","16 Haziran 2026"],["EFEKTİF TARİH","23 Ekim 2026"]])

    story.append(Paragraph("1. Teknik Değişiklik Özeti",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Mastercard, <b>Send by Mastercard Move</b> programı kapsamındaki Funding, "
        "MoneySend Payment ve Gaming Payment işlemlerini daha net tanımlamak amacıyla "
        "<b>DE108.SE03.SF05 (Transaction Purpose)</b> alanına 3 yeni "
        "<b>Transaction Purpose Value (TPV)</b> eklemektedir. Bu değerler, "
        "işlemin amacını ve niteliğini açıkça belirtmeyi sağlamaktadır.",ST['body']))
    story.append(Paragraph("Bankamızdan Beklenenler",ST['bold']))
    story.append(Paragraph("• <b>Acquirer — Opsiyonel (Optional):</b> Yeni TPV değerlerini gönderebilir; zorunlu değildir.",ST['bullet']))
    story.append(Paragraph("• <b>Issuer — Zorunlu (Mandated):</b> Funding, MoneySend Payment veya Gaming Payment işlemlerine katılıyorsa TPV 19, 20 ve 21 değerlerini alabilmeye hazır olmalıdır.",ST['bullet']))
    story.append(Paragraph("• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.",ST['bullet']))
    story.append(Spacer(1,6))

    story.append(Paragraph("2. Otorizasyon Etkisi — DE108.SE03.SF05",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "<b>DE108 (Additional Transaction Reference Data)</b>, Mastercard Send işlemlerinde "
        "gönderici, alıcı ve işlem düzeyindeki verileri Issuer'a iletmek için kullanılmaktadır. "
        "<b>SE03.SF05 (Transaction Purpose)</b> subfield'ına eklenen yeni değerler:",ST['body']))
    story.append(KeepTogether([
        tbl(ST,["Value","Açıklama","Kullanım Amacı"],[
            ["19","Lower Value","Düşük tutarlı işlemleri tanımlar; azaltılmış tutar limitleri uygulanır"],
            ["20","Me-to-Me","Gönderici ve alıcının aynı kişi/kurum olduğu işlemleri tanımlar"],
            ["21","Adult Entertainment","Yetişkin eğlence faaliyetleriyle ilişkili işlemleri tanımlar"],
        ],[20*mm,45*mm,104*mm]),
    ]))
    story.append(Paragraph(
        "<b>Mastercard Spec Notu:</b> DE108.SE03, Mastercard Spec'te (26.Q2) mevcut bir alandır. "
        "SF05 (Transaction Purpose) yeni değerler bu bültenle tanımlanmaktadır.",ST['nb']))

    story.append(Paragraph("Etkilenen Mesaj Tipleri",ST['bold']))
    story.append(msg_tbl(ST,[
        ["Mesaj Tipi","MTI"],
        ["Authorization Request","0100"],
    ],[130*mm,40*mm]))
    story.append(Spacer(1,6))

    story.append(Paragraph("3. Acquirer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Acquirer olarak bankamız, uygun Send işlemlerinde <b>DE108.SE03.SF05</b> alanına "
        "19, 20 veya 21 değerlerini opsiyonel olarak ekleyebilir. Kullanım koşulları "
        "ilgili program kılavuzlarında ayrıca belirtilecektir.",ST['body']))
    story.append(Paragraph("• Bu değerlerin gönderimi zorunlu değildir; programa katılım ve işlem tipine göre değişir.",ST['bullet']))
    story.append(Paragraph("• Value 21 (Adult Entertainment) özel bir kategori olup ilgili program standartlarına uyulması gerekmektedir.",ST['bullet']))
    story.append(Spacer(1,4))
    story.append(Paragraph("<b>Not:</b> Bu bülten yalnızca DMAS'ı etkilemektedir. Clearing tarafında değişiklik yoktur.",ST['nb']))

    story.append(Paragraph("4. Issuer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Issuer olarak bankamız, Funding, MoneySend Payment veya Gaming Payment işlemlerine "
        "katılıyorsa <b>DE108.SE03.SF05</b> alanında gelebilecek TPV değerlerini (19, 20, 21) "
        "doğru parse edip işlemelidir.",ST['body']))
    story.append(Paragraph("• Value <b>19 (Lower Value)</b> geldiğinde: Azaltılmış tutar limiti uygulanan düşük değerli işlem olduğu bilinmelidir.",ST['bullet']))
    story.append(Paragraph("• Value <b>20 (Me-to-Me)</b> geldiğinde: Gönderici ve alıcının aynı kişi/kurum olduğu bir işlemdir; risk değerlendirmesinde dikkate alınmalıdır.",ST['bullet']))
    story.append(Paragraph("• Value <b>21 (Adult Entertainment)</b> geldiğinde: Yetişkin içerikli işlem kategorisi; kart program kuralları ve yasal gereklilikler açısından özellikle değerlendirilmelidir.",ST['bullet']))

    story.append(Paragraph("5. Test Gereksinimleri",ST['h1'])); story.append(rule())
    story.append(Paragraph("Mastercard test yapılmasını önermektedir. Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. Efektif tarih olan <b>23 Ekim 2026</b> öncesinde tamamlanmalıdır.",ST['body']))
    story.append(KeepTogether([
        Paragraph("5.1 Acquirer Rolü — Test Senaryoları",ST['h2']),
        Paragraph("Kontrol edilecek noktalar:",ST['bold']),
        test_tbl(ST,["0100 mesajında DE108.SE03.SF05 alanına Value 19, 20 veya 21 doğru şekilde eklenebiliyor mu?"]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> MAS Simülatörünün default olarak onay dönüyor olması beklenir. TPV gönderimi opsiyonel olduğundan test, programın gerektirdiği durumlarda yapılmalıdır.",ST['ng']),
    ]))
    story.append(KeepTogether([
        Paragraph("5.2 Issuer Rolü — Test Senaryoları",ST['h2']),
        Paragraph("Kontrol edilecek noktalar:",ST['bold']),
        test_tbl(ST,[
            "BKM aracılığıyla gelen 0100'de DE108.SE03.SF05 Value 19, 20 ve 21 doğru parse ediliyor mu? Başarılı bir 0110 üretiyor muyuz?",
            "Value 21 (Adult Entertainment) için bankamızın ilgili risk/uyumluluk kuralları devreye giriyor mu?",
        ]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> BKM test mühendislerinden 0100 mesajına DE108.SE03.SF05 alanını her üç TPV değeri için ayrı ayrı eklemelerini talep etmek gerekebilir.",ST['no']),
    ]))
    story.extend(footer_rule(ST,"İlgili Dokümanlar: DMAS Guide  •  Mastercard Move MoneySend and Funding Transactions Program Standards"))
    doc.build(story); print("✓ GLB 13114.2")

# ══════════════════════════════════════════════════════════════════════
# GLB 12943.2
# ══════════════════════════════════════════════════════════════════════
def build_12943(out):
    ST=build_styles()
    BUL="GLB 12943.2 — Preventing Duplicate MoneySend Payment Transactions and Gaming Payment Transactions"
    doc=make_doc(out,"GLB 12943.2",make_footer(BUL))
    story=[]
    cover(story,"GLB 12943.2",
        "Preventing Duplicate MoneySend\nPayment Transactions and Gaming\nPayment Transactions",
        "Mastercard Switching Release Announcement — 26.Q4",
        [["AUDIENCE","Acquirer, Issuer, Processor, Network Enablement Partner"],
         ["SİSTEM","Dual Message Authorization System"],
         ["RELEASE","26.Q4"],["BÖLGE","Global"],
         ["YAYIM TARİHİ","16 Haziran 2026"],["EFEKTİF TARİH","10 Kasım 2026"]])

    story.append(Paragraph("1. Teknik Değişiklik Özeti",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Mastercard, MoneySend Payment ve Gaming Payment işlemlerinde duplicate (mükerrer) "
        "otorizasyon tespiti ve otomatik reddi için bir mekanizma devreye almaktadır. "
        "Bu mekanizma Mastercard Network'te çalışır; Issuer'a mükerrer mesaj iletilmez. "
        "Bülten ayrıca <b>DE48.SE84 (Merchant Advice Code)</b> alanına 3 yeni değer eklemektedir.",ST['body']))
    story.append(Paragraph("Duplicate Tespiti Kriterleri",ST['bold']))
    story.append(KeepTogether([
        tbl(ST,["DE","Alan Adı","Açıklama"],[
            ["DE2","PAN","Kart numarası aynı olmalı"],
            ["DE7","Transmission Date and Time","Dakika bazında aynı olmalı"],
            ["DE11","STAN","Aynı Sistem İzleme Denetim Numarası"],
            ["DE32","Acquiring Institution ID","Aynı acquirer"],
            ["DE33","Forwarding Institution ID","Varsa aynı olmalı"],
            ["DE42","Acceptor ID","Varsa aynı olmalı"],
        ],[20*mm,55*mm,94*mm]),
        Spacer(1,4),
        Paragraph("<b>Zaman penceresi:</b> Orijinal mesajdan en az 60 saniye, en fazla 24 saat sonra gönderilen mesaj duplicate olarak değerlendirilir.",ST['ny']),
    ]))
    story.append(Paragraph("Bankamızdan Beklenenler",ST['bold']))
    story.append(Paragraph("• <b>Acquirer — Zorunlu (Mandated):</b> DE39=94 ve DE48.SE84 yeni değerlerini alabilmeye hazır olunmalıdır.",ST['bullet']))
    story.append(Paragraph("• <b>Issuer — Bilgilendirme (Informational):</b> Duplicate tespitinde Issuer'a mesaj iletilmez; yeni Merchant Advice Code değerlerinden haberdar olunmalıdır.",ST['bullet']))
    story.append(Paragraph("• Efektif tarih: <b>10 Kasım 2026 (26.Q4)</b>.",ST['bullet']))
    story.append(Spacer(1,6))

    story.append(Paragraph("2. Otorizasyon Etkisi — Duplicate Akışı ve DE48.SE84",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Bir işlem duplicate olarak tespit edildiğinde Mastercard Network, mesajı Issuer'a "
        "iletmez; doğrudan Acquirer'a aşağıdaki içerikle yanıt üretir:",ST['body']))
    story.append(KeepTogether([
        tbl(ST,["Alan","Değer","Açıklama"],[
            ["DE39","94","Duplicate transmission detected — işlem reddedildi"],
            ["DE48.SE84","06","Original message approved — orijinal işlem onaylanmıştı"],
            ["DE48.SE84","07","Original message declined — orijinal işlem reddedilmişti"],
            ["DE48.SE84","08","Original message approval status unknown — orijinal işlemin durumu bilinmiyor"],
        ],[25*mm,20*mm,124*mm]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> DE48.SE84 değerleri 06, 07 ve 08 yalnızca MoneySend Payment ve Gaming Payment işlemleri için geçerlidir. Mastercard Spec'te (26.Q2) DE48.SE84 alanı mevcut olmakla birlikte bu değerler bu bültenle eklenmektedir.",ST['nb']),
    ]))
    story.append(Paragraph("Etkilenen Mesaj Tipleri",ST['bold']))
    story.append(msg_tbl(ST,[
        ["Mesaj Tipi","MTI"],
        ["Authorization Request Response (Mastercard'ın otomatik ürettiği)","0110"],
    ],[130*mm,40*mm]))
    story.append(Spacer(1,6))

    story.append(Paragraph("3. Acquirer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Acquirer olarak bankamız, gönderdiğimiz 0100 mesajına karşılık <b>DE39=94</b> "
        "ile dönen bir 0110 alabilir. Bu yanıtın doğru işlenebilmesi kritiktir.",ST['body']))
    story.append(Paragraph("• <b>DE39=94</b> alındığında: İşlemin mükerrer olduğu Mastercard tarafından tespit edilmiştir. Tekrar gönderim yapılmamalıdır.",ST['bullet']))
    story.append(Paragraph("• <b>DE48.SE84=06</b>: Orijinal işlem onaylanmıştı; müşteri işlemi zaten tamamlanmış demektir.",ST['bullet']))
    story.append(Paragraph("• <b>DE48.SE84=07</b>: Orijinal işlem reddedilmişti; müşteriye red bilgisi verilmelidir.",ST['bullet']))
    story.append(Paragraph("• <b>DE48.SE84=08</b>: Orijinal işlemin durumu belirsiz; ek araştırma gerekebilir.",ST['bullet']))
    story.append(Paragraph("• Terminal önyüzünde DE39=94 için uygun hata mesajı gösterilmelidir.",ST['bullet']))

    story.append(Paragraph("4. Issuer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Bu bültet Issuer için <b>Informational</b> niteliktedir. Duplicate tespit edildiğinde "
        "Issuer'a herhangi bir mesaj iletilmez; işlem Mastercard Network'te sonuçlanır. "
        "Ancak Issuer'ların yeni DE48.SE84 değerlerinden (06, 07, 08) haberdar olması gerekmektedir.",ST['body']))
    story.append(Paragraph("<b>Not:</b> Issuer için aktif implementasyon yükümlülüğü bulunmamaktadır. Mevcut sistemlerde bilinen Merchant Advice Code değer setinin güncellenmesi yeterlidir.",ST['nb']))

    story.append(Paragraph("5. Test Gereksinimleri",ST['h1'])); story.append(rule())
    story.append(Paragraph("Mastercard test yapılmasını önermektedir. Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. Efektif tarih olan <b>10 Kasım 2026</b> öncesinde tamamlanmalıdır.",ST['body']))
    story.append(KeepTogether([
        Paragraph("5.1 Acquirer Rolü — Test Senaryoları",ST['h2']),
        Paragraph("Kontrol edilecek noktalar:",ST['bold']),
        test_tbl(ST,[
            "0110 yanıtında DE39=94 alındığında sistem doğru tepki veriyor mu? Terminalde hata mesajı gösteriliyor mu?",
            "DE48.SE84 değerleri 06, 07 ve 08 doğru parse ediliyor mu? Her değer için doğru iş akışı tetikleniyor mu?",
        ]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> MAS Simülatörünün default olarak onay dönüyor olması beklenir. DE39=94 senaryosu için BKM test mühendislerinden duplicate tespiti senaryosunu Run etmeleri istenmelidir.",ST['ng']),
    ]))
    story.extend(footer_rule(ST,"İlgili Dokümanlar: DMAS Guide  •  Mastercard MoneySend and Funding Transactions Implementation and Operations"))
    doc.build(story); print("✓ GLB 12943.2")

# ══════════════════════════════════════════════════════════════════════
# GLB 13300.2
# ══════════════════════════════════════════════════════════════════════
def build_13300(out):
    ST=build_styles()
    BUL="GLB 13300.2 — Introducing Mastercard Send Online Payment Returns"
    doc=make_doc(out,"GLB 13300.2",make_footer(BUL))
    story=[]
    cover(story,"GLB 13300.2",
        "Introducing Mastercard Send\nOnline Payment Returns",
        "Mastercard Switching Release Announcement — 26.Q4",
        [["AUDIENCE","Acquirer (OI), Issuer (RI), Processor, Network Enablement Partner"],
         ["SİSTEM","Dual Message Clearing System"],
         ["RELEASE","26.Q4"],["BÖLGE","Global (Güney Afrika domestic hariç)"],
         ["YAYIM TARİHİ","16 Haziran 2026"],["EFEKTİF TARİH","23 Ekim 2026"]])

    story.append(Paragraph("1. Teknik Değişiklik Özeti",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Mastercard, onaylanmış MoneySend Payment ve Gaming Payment işlemleri için "
        "Receiving Institution (RI) tarafından başlatılan otomatik iade mekanizması "
        "sunmaktadır. Mevcut durumda RI'lar iade için Form 1268 gibi manuel süreçlere "
        "başvurmak zorundaydı; bu bültenle otomatik reversal akışı devreye girmektedir.",ST['body']))
    story.append(Paragraph(
        "Bu bülten yalnızca <b>Dual Message Clearing System</b>'i etkilemektedir. "
        "Authorization tarafında değişiklik yoktur.",ST['body']))
    story.append(Paragraph("Bankamızdan Beklenenler",ST['bold']))
    story.append(Paragraph("• <b>OI (Acquirer) — Zorunlu (Mandated):</b> DE25=4351 ve DE72 RI01-RI25 kodlarını 1442-450 mesajlarında alabilmeye hazır olunmalıdır.",ST['bullet']))
    story.append(Paragraph("• <b>RI (Issuer) — Opsiyonel (Optional):</b> RI, iade göndermek isterse 1442-450 mesajında DE25=4351 ve DE72 kodlarını kullanabilir.",ST['bullet']))
    story.append(Paragraph("• IPM MPE güncellemelerinden haberdar olunmalı ve sistem parametrelerine yansıtılmalıdır.",ST['bullet']))
    story.append(Paragraph("• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.",ST['bullet']))
    story.append(Spacer(1,6))

    story.append(Paragraph("2. Clearing Etkisi — Yeni DE ve Değerler",ST['h1'])); story.append(rule())

    story.append(KeepTogether([
        Paragraph("DE25 — Yeni Message Reason Code",ST['h2']),
        tbl(ST,["DE25 Değeri","Açıklama","Geçerlilik"],
            [["4351","Reversal – RI Initiated Funds Return","Tüm Mastercard mesajları (Maestro POS, ATM ve Cirrus dahil)"]],
            [22*mm,75*mm,72*mm]),
        Spacer(1,4),
        Paragraph("Etkilenen Clearing Mesajları",ST['bold']),
        msg_tbl(ST,[["Mesaj Tipi","MTI"],["First Chargeback (Full)","1442-450"]],[130*mm,40*mm]),
    ]))
    story.append(Spacer(1,6))

    story.append(KeepTogether([
        Paragraph("DE72 — RI İade Gerekçe Kodları (RI01–RI25)",ST['h2']),
        Paragraph("DE72 (Data Record), DE25=4351 olduğunda <b>zorunlu</b> olarak gönderilmelidir (Error 3189). RI01–RI25 kodları iade gerekçesini belirtir:",ST['body']),
        tbl(ST,["Kod","İade Gerekçesi"],[
            ["RI01","RI fonları Gönderici'ye iade etmek zorunda"],
            ["RI02","Alıcı fonları reddetti"],
            ["RI03","Alıcı otorizasyondan 30 gün içinde fonları almadı"],
            ["RI04","RI uyum veya düzenleyici endişe"],
            ["RI05","Belirtilen hesap bloke — işlem yapılamıyor"],
            ["RI06","Geçersiz Gönderici hesap tipi"],
            ["RI07","Alıcı hesabında bu işlem türü yasak"],
            ["RI08","Gönderici, Alıcı tarafından tanınmıyor"],
            ["RI09","Alıcı tarafından gerekçe belirtilmedi"],
            ["RI10","Uyum için gereken Gönderici hesap bilgisi/tanımlayıcı eksik"],
            ["RI11","Uyum için gereken Gönderici adı/adresi eksik"],
            ["RI12","Uyum için gereken Alıcı adı/adresi eksik"],
            ["RI13","Belirtilen hesap kapatılmış"],
            ["RI14","Dolandırıcılık (Fraud)"],
            ["RI15","Hesap mevcut değil veya geçersiz"],
            ["RI16","Hesap limiti aşıldı"],
            ["RI17","Zorunlu bilgi eksik veya yetersiz"],
            ["RI18","Mükerrer İşlem ID"],
            ["RI19","Geçersiz yönlendirme/konfigürasyon"],
            ["RI20","Sistem hatası veya zaman aşımı"],
            ["RI21","Ödeme amacı bilgisi yetersiz"],
            ["RI22","Alıcı Devlet Kimliği hatalı"],
            ["RI23","Kart süresi dolmuş"],
            ["RI24","Geçersiz karakter, uzunluk veya değer"],
            ["RI25","Geçersiz Alıcı hesap tipi/banka bilgileri"],
        ],[18*mm,151*mm]),
    ]))
    story.append(Spacer(1,6))

    story.append(Paragraph("3. Yeni Edit Kuralları",ST['h1'])); story.append(rule())
    story.append(KeepTogether([
        tbl(ST,["Error No","Alan","Gereksinim","Kontrol Eden"],[
            ["3188","DE25","DE25=4351 yalnızca 1442-450 mesajında geçerlidir; diğer mesaj tiplerinde hata üretir","Her ikisi"],
            ["3189","DE72","DE25=4351 olduğunda DE72 zorunludur","Her ikisi"],
            ["3190","DE31.SF3","DE25=4351 olduğunda işlem tarihi, orijinal işlemden 90 günü geçemez","Her ikisi"],
        ],[20*mm,20*mm,100*mm,29*mm]),
    ]))
    story.append(Spacer(1,4))
    story.append(Paragraph("<b>Not:</b> Bu edit kuralları Collection Only mesajlar için uygulanmaz.",ST['nb']))

    story.append(Paragraph("4. IPM MPE Güncellemeleri",ST['h1'])); story.append(rule())
    story.append(KeepTogether([
        tbl(ST,["IPM MPE Tablosu","Güncellenen Alan"],[
            ["IP0011T1: Expanded MTI/Function/Reason Codes","Expanded MTI, Function, Reason Code"],
            ["IP0015T1: IPM Error Messages","Error Number, IPM Error Message Text"],
            ["IP0025T1: Message Reason Codes","Message Reason Codes"],
            ["IP0097T1: Message Reason Code Restrictions","MTI, Function code, Reason code"],
        ],[95*mm,74*mm]),
    ]))
    story.append(Spacer(1,6))

    story.append(Paragraph("5. OI (Acquirer) Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("OI olarak bankamız, RI'nin başlattığı iade işlemini 1442-450 mesajında alabilmelidir:",ST['body']))
    story.append(Paragraph("• 1442-450 mesajında <b>DE25=4351</b> ve <b>DE72 RI01-RI25</b> kodlarını doğru parse edip işlemelidir.",ST['bullet']))
    story.append(Paragraph("• 90 gün kısıtlaması: Orijinal işlemden 90 günden sonra gelen iade talepleri Error 3190 ile reddedilecektir.",ST['bullet']))
    story.append(Paragraph("• IPM MPE tablo güncellemelerinin sistem parametrelerine yansıtılması gerekmektedir.",ST['bullet']))

    story.append(Paragraph("6. RI (Issuer) Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("RI olarak bankamız, gerektiğinde 1442-450 mesajıyla iade başlatabilir:",ST['body']))
    story.append(Paragraph("• <b>DE25=4351</b> ve uygun <b>DE72 kodu</b> (RI01-RI25) ile First Chargeback (Full)/1442-450 gönderilebilir.",ST['bullet']))
    story.append(Paragraph("• İade, orijinal işlemden itibaren <b>90 gün</b> içinde yapılmalıdır.",ST['bullet']))
    story.append(Paragraph("• Bu bültet Issuer (RI) için opsiyonel olmakla birlikte, RI sistemlerinin DE25=4351 ve DE72 alanlarını desteklemeye hazır olması gerekmektedir.",ST['bullet']))
    story.append(Paragraph("<b>Not:</b> Bu bültenin Güney Afrika domestic işlemleri için geçerliliği yoktur.",ST['no']))
    story.extend(footer_rule(ST,"İlgili Dokümanlar: DMCS Guide  •  GLB 13351 26.Q4 IPM MPE Table Updates"))
    doc.build(story); print("✓ GLB 13300.2")

# ══════════════════════════════════════════════════════════════════════
# GLB 13177.3
# ══════════════════════════════════════════════════════════════════════
def build_13177(out):
    ST=build_styles()
    BUL="GLB 13177.3 — Enhancing Reconciliation of Clearing Outputs"
    doc=make_doc(out,"GLB 13177.3",make_footer(BUL))
    story=[]
    cover(story,"GLB 13177.3",
        "Enhancing Reconciliation of\nClearing Outputs",
        "Mastercard Switching Release Announcement — 26.Q4",
        [["AUDIENCE","Acquirer, Issuer, Processor, Network Enablement Partner"],
         ["SİSTEM","Dual Message Clearing System"],
         ["RELEASE","26.Q4"],["BÖLGE","Global"],
         ["YAYIM TARİHİ","16 Haziran 2026"],["EFEKTİF TARİH","23 Ekim 2026"]])

    story.append(Paragraph("1. Teknik Değişiklik Özeti",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Mastercard, Dual Message Clearing System'deki mutabakat (reconciliation) sürecini "
        "iyileştirmektedir. Bu kapsamda tüm finansal, mutabakat özeti ve finansal pozisyon "
        "detay mesajlarına işlem düzeyinde bir mutabakat tanımlayıcısı eklenmektedir. "
        "Bu değişiklik iki temel unsur içermektedir:",ST['body']))
    story.append(Paragraph("• <b>PDS0300</b> yeniden adlandırılmakta (Reconciled File → Reconciliation Identifier) ve subfield yapısı değiştirilmektedir.",ST['bullet']))
    story.append(Paragraph("• <b>PDS0105.SF4</b> yeniden tanımlanmakta; Clearing Cycle (Poz. 1-2) ve Sequence Number (Poz. 3-5) olarak ayrılmaktadır.",ST['bullet']))
    story.append(Paragraph("Bankamızdan Beklenenler",ST['bold']))
    story.append(Paragraph("• <b>Acquirer ve Issuer — Zorunlu (Mandated):</b> PDS0300 (Reconciliation Identifier) alanını ilgili clearing mesajlarında alabilmeye ve işleyebilmeye hazır olunmalıdır.",ST['bullet']))
    story.append(Paragraph("• PDS0105.SF4'ün yeni yapısına (Clearing Cycle + Sequence Number) uyum sağlanmalıdır.",ST['bullet']))
    story.append(Paragraph("• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.",ST['bullet']))
    story.append(Spacer(1,6))

    story.append(Paragraph("2. Clearing Etkisi — PDS0300 ve PDS0105 Değişiklikleri",ST['h1'])); story.append(rule())

    story.append(KeepTogether([
        Paragraph("PDS0300 — Reconciliation Identifier (Rename + Yeniden Tanım)",ST['h2']),
        Paragraph("Mevcut <b>PDS0300 (Reconciled, File)</b> alanı, <b>PDS0300 (Reconciliation Identifier)</b> olarak yeniden adlandırılmaktadır. Mevcut subfield yapısı (1-4) kaldırılmaktadır. Yeni yapıda PDS0300:",ST['body']),
        Paragraph("• 25 bayt sabit uzunluklu (n-25; TAGLLL) bir tanımlayıcıdır.",ST['bullet']),
        Paragraph("• Her müşteri için clearing cycle başına Mastercard tarafından atanır.",ST['bullet']),
        Paragraph("• Settlement Advisement, T112 ve T140 raporlarında tutarlı şekilde yer alır.",ST['bullet']),
        Spacer(1,4),
        Paragraph("<b>Mastercard Spec Notu:</b> PDS0300, Mastercard Spec'te (26.Q2) 'Reconciled, File' adıyla mevcut bir alandır. Bu bültenle isim değişikliği ve subfield yapısının kaldırılması söz konusudur.",ST['nb']),
    ]))
    story.append(Spacer(1,6))

    story.append(KeepTogether([
        Paragraph("PDS0300 Uygulandığı Clearing Mesajları",ST['bold']),
        msg_tbl(ST,[
            ["Mesaj Tipi","MTI"],
            ["First Presentment","1240"],
            ["Second Presentment","1240"],
            ["First Chargeback / Arbitration Chargeback","1442"],
            ["Fee Collection","1740"],
            ["File Currency Summary","1644-680"],
            ["Financial Position Detail","1644-685"],
            ["Settlement Position Detail","1644-688"],
            ["Financial Detail Addendum","1644-696"],
        ],[130*mm,40*mm]),
    ]))
    story.append(Spacer(1,6))

    story.append(KeepTogether([
        Paragraph("PDS0105.SF4 — File Sequence Number Yeniden Tanımı",ST['h2']),
        Paragraph("Mastercard tarafından üretilen dosyalarda PDS0105.SF4 (File Sequence Number) alanı yeniden yapılandırılmaktadır:",ST['body']),
        tbl(ST,["Pozisyon","Alan","Format"],[
            ["1-2","Clearing Cycle","n-2, sağa hizalı"],
            ["3-5","Sequence Number","n-3, sağa hizalı"],
        ],[25*mm,60*mm,84*mm]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> Bu değişiklik yalnızca Mastercard'ın ürettiği dosyalar için geçerlidir. Müşteriler kendi clearing dosyalarını Mastercard'a gönderirken mevcut süreçlerini sürdürebilir.",ST['ny']),
    ]))
    story.append(Spacer(1,6))

    story.append(Paragraph("3. Acquirer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("Acquirer olarak bankamız, aşağıdaki değişikliklerden etkilenmektedir:",ST['body']))
    story.append(Paragraph("• <b>PDS0300</b>'ün yeni adı ve yapısıyla 1442, 1740, 1644-685 ve 1644-688 mesajlarında gelmesi beklenmeli ve mutabakat süreçleri buna göre güncellenmelidir.",ST['bullet']))
    story.append(Paragraph("• Settlement Advisement'taki 'Clearing File Reference ID' alanı artık 'Reconciliation Identifier' olarak görünecektir.",ST['bullet']))
    story.append(Paragraph("• PDS0300'ün artık zorunlu mutabakat kategorisi olduğu bilinmelidir (eskiden opsiyoneldi).",ST['bullet']))
    story.append(Paragraph("• PDS0105.SF4'ün yeni yapısına (Clearing Cycle + Sequence Number) uyum sağlanmalıdır.",ST['bullet']))

    story.append(Paragraph("4. Issuer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("Issuer olarak bankamız, aşağıdaki değişikliklerden etkilenmektedir:",ST['body']))
    story.append(Paragraph("• <b>PDS0105.SF4</b>'ün Poz. 1-2'si artık clearing cycle'ı temsil etmekte; Value 99 desteklenmeyecektir.",ST['bullet']))
    story.append(Paragraph("• <b>PDS0300</b>'ün yeni adı ve yapısıyla 1240, 1442, 1740, 1644 mesajlarında gelmesi beklenmeli ve mutabakat süreçleri buna göre güncellenmelidir.",ST['bullet']))
    story.append(Paragraph("• Settlement Advisement'taki 'Clearing File Reference ID' artık 'Reconciliation Identifier' olacaktır.",ST['bullet']))
    story.append(Paragraph("<b>Not:</b> Bu bültenin Authorization veya Single Message tarafında herhangi bir etkisi bulunmamaktadır.",ST['nb']))
    story.extend(footer_rule(ST,"İlgili Dokümanlar: DMCS Guide  •  Settlement Manual  •  GLB 13574 Release 26.Q4 FAQ"))
    doc.build(story); print("✓ GLB 13177.3")

# ══════════════════════════════════════════════════════════════════════
# GLB 13264.2
# ══════════════════════════════════════════════════════════════════════
def build_13264(out):
    ST=build_styles()
    BUL="GLB 13264.2 — Identifying Issuer-Initiated Person-to-Person Payment and Funding Transactions"
    doc=make_doc(out,"GLB 13264.2",make_footer(BUL))
    story=[]
    cover(story,"GLB 13264.2",
        "Identifying Issuer-Initiated\nPerson-to-Person Payment and\nFunding Transactions",
        "Mastercard Switching Release Announcement — 26.Q4",
        [["AUDIENCE","Acquirer, Issuer, Processor, Network Enablement Partner"],
         ["SİSTEM","Dual Message Authorization System  •  Dual Message Clearing System"],
         ["RELEASE","26.Q4"],["BÖLGE","Global"],
         ["YAYIM TARİHİ","16 Haziran 2026"],["EFEKTİF TARİH","23 Ekim 2026"]])

    story.append(Paragraph("1. Teknik Değişiklik Özeti",ST['h1'])); story.append(rule())
    story.append(Paragraph(
        "Mastercard, MoneySend Payment ve Funding Transactions Program kapsamında "
        "Issuer tarafından başlatılan P2P (Person-to-Person) işlemlerini tanımlamak "
        "amacıyla iki yeni <b>Transaction Type Identifier (TTI)</b> tanımlamaktadır. "
        "Bu değerler hem <b>DE48.SE77</b> (Authorization) hem de <b>PDS0043</b> "
        "(Clearing) alanlarına eklenmektedir.",ST['body']))
    story.append(Paragraph(
        "<b>Önemli:</b> Yeni TTI'ların kullanımı, Mastercard tarafından belirlenecek "
        "kriterlere ve coğrafi kullanılabilirliğe göre vaka bazında onaylanacaktır.",ST['body']))
    story.append(Paragraph("Bankamızdan Beklenenler",ST['bold']))
    story.append(Paragraph("• <b>Acquirer (TTI kullanımı onaylananlar) — Zorunlu:</b> C09 ve F09 değerlerini DE48.SE77 ve PDS0043'te gönderebilmelidir.",ST['bullet']))
    story.append(Paragraph("• <b>Issuer — Zorunlu:</b> C09 ve F09 değerlerini DE48.SE77 ve PDS0043'te alabilmelidir.",ST['bullet']))
    story.append(Paragraph("• Yeni ve değiştirilmiş edit kurallarına uyum sağlanmalıdır.",ST['bullet']))
    story.append(Paragraph("• IPM MPE güncellemelerinden haberdar olunmalıdır.",ST['bullet']))
    story.append(Paragraph("• Efektif tarih: <b>23 Ekim 2026 (26.Q4)</b>.",ST['bullet']))
    story.append(Spacer(1,6))

    story.append(Paragraph("2. Yeni TTI Değerleri — DE48.SE77 ve PDS0043",ST['h1'])); story.append(rule())
    story.append(KeepTogether([
        tbl(ST,["Value","Açıklama","Kullanım Alanı"],[
            ["C09","Issuer-Initiated P2P","MoneySend Payment Transaction (Processing Code = 28)"],
            ["F09","Issuer-Initiated P2P","Funding Transaction (Processing Code = 00)"],
        ],[20*mm,50*mm,99*mm]),
        Spacer(1,4),
        Paragraph("<b>Mastercard Spec Notu:</b> DE48.SE77 (Transaction Type Identifier) Mastercard Spec'te (26.Q2) mevcut bir alandır. C09 ve F09 değerleri bu bültenle eklenmektedir. PDS0043 de mevcut bir clearing alanıdır.",ST['nb']),
    ]))
    story.append(Spacer(1,6))

    story.append(Paragraph("3. Otorizasyon Etkisi — DE48.SE77",ST['h1'])); story.append(rule())
    story.append(Paragraph("DE48.SE77 alanı otorizasyon mesajlarında işlem tipi tanımlayıcısını taşır.",ST['body']))
    story.append(Paragraph("Etkilenen Mesaj Tipleri",ST['bold']))
    story.append(msg_tbl(ST,[
        ["Mesaj Tipi","MTI"],
        ["Authorization Request","0100"],
        ["Reversal Request","0400"],
    ],[130*mm,40*mm]))
    story.append(Spacer(1,6))

    story.append(Paragraph("4. Clearing Etkisi — PDS0043 ve Edit Güncellemeleri",ST['h1'])); story.append(rule())
    story.append(Paragraph("Clearing tarafında TTI bilgisi <b>PDS0043 (Transaction Type Identifier)</b> alanında taşınmaktadır.",ST['body']))
    story.append(Paragraph("Etkilenen Clearing Mesajları",ST['bold']))
    story.append(msg_tbl(ST,[
        ["Mesaj Tipi","MTI"],
        ["First Presentment","1240"],
    ],[130*mm,40*mm]))
    story.append(Spacer(1,4))

    story.append(KeepTogether([
        Paragraph("Edit Değişiklikleri — Özet",ST['bold']),
        tbl(ST,["Error No","Alan","Değişiklik Tipi","İçerik"],[
            ["2947","PDS0043","Yeni Edit","PDS0043 C09 veya F09 içermelidir"],
            ["2275","PDS0043","Değiştirilen Edit","C09 ve F09 geçerli değer listesine eklendi"],
            ["1066","PDS0043","Değiştirilen Edit","C09 ve F09'u kapsayacak şekilde güncellendi"],
            ["2898","DE26","Değiştirilen Edit","C09 ve F09 için MCC doğrulaması güncellendi"],
            ["2502","PDS0043","Değiştirilen Edit","C09 için Payment Detail Addendum zorunluluğu eklendi"],
            ["0022","PDS0023","Değiştirilen Edit","C09 için Terminal Type doğrulaması güncellendi"],
            ["1023","DE38","Değiştirilen Edit","C09 için Approval Code zorunluluğu eklendi"],
        ],[20*mm,20*mm,32*mm,97*mm]),
    ]))
    story.append(Spacer(1,4))
    story.append(Paragraph("<b>Interchange:</b> TTI F09 → IRD Q2 (General P2P) | TTI C09 → IRD Q2 (General P2P)",ST['ny']))

    story.append(Paragraph("5. IPM MPE Güncellemeleri",ST['h1'])); story.append(rule())
    story.append(KeepTogether([
        tbl(ST,["IPM MPE Tablosu","Güncellenen Alan"],[
            ["IP0015T1: IPM Error Messages","Error Number, IPM Error Message Text"],
            ["IP0304T1: Transaction Type Identifier and AB Code","Transaction Type Identifier"],
            ["IP3001T1: Payment Transaction Type Codes","N/A"],
        ],[95*mm,74*mm]),
    ]))
    story.append(Spacer(1,6))

    story.append(Paragraph("6. Acquirer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("Acquirer olarak bankamız (yalnızca Mastercard tarafından TTI kullanımı onaylananlar):",ST['body']))
    story.append(Paragraph("• <b>DE48.SE77</b> alanına C09 veya F09 değerini doğru şekilde ekleyerek 0100 mesajı göndermelidir.",ST['bullet']))
    story.append(Paragraph("• Clearing'de <b>PDS0043</b> alanına C09 veya F09 ile 1240 gönderilebilmelidir.",ST['bullet']))
    story.append(Paragraph("• Yeni ve değiştirilen edit kurallarına uyum sağlanmalıdır.",ST['bullet']))
    story.append(Paragraph("• IPM MPE tablo güncellemeleri sistem parametrelerine yansıtılmalıdır.",ST['bullet']))

    story.append(Paragraph("7. Issuer Etkisi",ST['h1'])); story.append(rule())
    story.append(Paragraph("Issuer olarak bankamız:",ST['body']))
    story.append(Paragraph("• 0100 mesajında gelen <b>DE48.SE77</b> alanındaki C09 ve F09 değerlerini doğru parse edip işlemelidir.",ST['bullet']))
    story.append(Paragraph("• 1240 mesajında gelen <b>PDS0043</b> alanındaki C09 ve F09 değerlerini clearing süreçlerinde doğru kullanmalıdır.",ST['bullet']))
    story.append(Paragraph("• Edit kuralı güncellemelerinden haberdar olunmalı ve sistemlerin buna uygun davrandığı doğrulanmalıdır.",ST['bullet']))

    story.append(Paragraph("8. Test Gereksinimleri",ST['h1'])); story.append(rule())
    story.append(Paragraph("Mastercard test yapılmasını önermektedir. Testler BKM bünyesindeki <b>MAS Simülatörü</b> üzerinden gerçekleştirilir. Efektif tarih olan <b>23 Ekim 2026</b> öncesinde tamamlanmalıdır.",ST['body']))
    story.append(KeepTogether([
        Paragraph("8.1 Acquirer Rolü — Test Senaryoları",ST['h2']),
        Paragraph("Kontrol edilecek noktalar:",ST['bold']),
        test_tbl(ST,[
            "0100 mesajında DE48.SE77 alanına C09 ve F09 değerleri doğru şekilde gönderiliyor mu?",
            "Edit kuralı ihlali durumunda (örn. yanlış DE3/PDS0043 kombinasyonu) beklenen hata alınıyor mu?",
        ]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> MAS Simülatörünün default olarak onay dönüyor olması beklenir. C09 ve F09 değerlerinin 0100 mesajında doğru gönderildiği MAS simülatör logu üzerinden kontrol edilir.",ST['ng']),
    ]))
    story.append(KeepTogether([
        Paragraph("8.2 Issuer Rolü — Test Senaryoları",ST['h2']),
        Paragraph("Kontrol edilecek noktalar:",ST['bold']),
        test_tbl(ST,[
            "BKM aracılığıyla gelen 0100'de DE48.SE77 C09 ve F09 değerleri doğru parse ediliyor mu? Başarılı bir 0110 üretiyor muyuz?",
        ]),
        Spacer(1,4),
        Paragraph("<b>Not:</b> BKM test mühendislerinden 0100 mesajına DE48.SE77 alanını C09 ve F09 için ayrı ayrı eklemelerini talep etmek gerekecektir.",ST['no']),
    ]))
    story.extend(footer_rule(ST,"İlgili Dokümanlar: DMAS Guide  •  DMCS Guide  •  Mastercard Move MoneySend and Funding Transactions Program Standards"))
    doc.build(story); print("✓ GLB 13264.2")

if __name__=="__main__":
    build_13114("/mnt/user-data/outputs/GLB_13114_2_Ozet.pdf")
    build_12943("/mnt/user-data/outputs/GLB_12943_2_Ozet.pdf")
    build_13300("/mnt/user-data/outputs/GLB_13300_2_Ozet.pdf")
    build_13177("/mnt/user-data/outputs/GLB_13177_3_Ozet.pdf")
    build_13264("/mnt/user-data/outputs/GLB_13264_2_Ozet.pdf")
