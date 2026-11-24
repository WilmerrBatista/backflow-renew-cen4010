"""Rebuild the report PDF from editable report-content.json.
Optional authoring dependencies: pip install reportlab Pillow
The application itself uses only Python standard-library modules.
"""
from pathlib import Path
from html import escape
import json
import re
from PIL import Image as PILImage
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
DOCS=Path(__file__).resolve().parent
OUTPUTS=DOCS

def rich_text(text):
    safe=escape(text).replace("&lt;br/&gt;","<br/>")
    def replace(match):
        raw=match.group(0)
        url=raw.rstrip(".,;)")
        suffix=raw[len(url):]
        return f'<link href="{url}" color="#000000">{url}</link>'+suffix
    return re.sub(r"https?://[^\s<>]+",replace,safe)

def setup_fonts():
    candidates = [("Arial", Path("C:/Windows/Fonts/arial.ttf"), Path("C:/Windows/Fonts/arialbd.ttf"))]
    for name, regular, bold in candidates:
        if regular.exists() and bold.exists():
            pdfmetrics.registerFont(TTFont(name, str(regular)))
            pdfmetrics.registerFont(TTFont(name+"-Bold", str(bold)))
            pdfmetrics.registerFontFamily(name, normal=name, bold=name+"-Bold", italic=name, boldItalic=name+"-Bold")
            return name, name+"-Bold"
    return "Helvetica", "Helvetica-Bold"

def build_pdf(pages):
    regular, bold = setup_fonts()
    style = {
        "title": ParagraphStyle("Title", fontName=bold,fontSize=20,leading=24,spaceAfter=15,textColor=colors.black),
        "h": ParagraphStyle("Heading",fontName=bold,fontSize=12,leading=16,spaceBefore=9,spaceAfter=5,textColor=colors.black,keepWithNext=True),
        "p": ParagraphStyle("Body",fontName=regular,fontSize=10.5,leading=14.5,spaceAfter=9,textColor=colors.black),
        "caption": ParagraphStyle("Caption",fontName=regular,fontSize=9,leading=12,spaceAfter=8,textColor=colors.black),
        "cell": ParagraphStyle("Cell",fontName=regular,fontSize=9.3,leading=12.4,textColor=colors.black),
        "headcell": ParagraphStyle("HeadCell",fontName=bold,fontSize=9.3,leading=12.4,textColor=colors.white),
        "code": ParagraphStyle("Code",fontName="Courier",fontSize=9.5,leading=14,spaceAfter=9,textColor=colors.black),
    }
    width = letter[0]-2*46
    filename = OUTPUTS / "Backflow_Renew_Final_Report.pdf"
    doc = SimpleDocTemplate(str(filename),pagesize=letter,leftMargin=46,rightMargin=46,topMargin=44,bottomMargin=40,title="Backflow Renew Final Solution Design Report",author="Wilmer Batista")
    story=[]
    def par(text, kind="p"):
        return Paragraph(rich_text(text),style[kind])
    for n,page in enumerate(pages):
        if n: story.append(PageBreak())
        story.append(par(page["title"],"title"))
        for e in page["elements"]:
            t=e["type"]
            if t in ("p","h","caption"):
                story.append(par(e["text"], t))
            elif t=="code":
                story.append(par(e["text"].replace("\n","<br/>"),"code"))
            elif t=="list":
                for i,item in enumerate(e["items"],1): story.append(par(f"{i}. {item}"))
            elif t=="image":
                path=DOCS/e["path"]
                if not path.exists(): raise FileNotFoundError(path)
                iw,ih=PILImage.open(path).size
                ratio=min(width/iw,e.get("max_height",500)/ih)
                img=Image(str(path),width=iw*ratio,height=ih*ratio)
                img.hAlign="CENTER"
                story.append(img)
                story.append(Spacer(1,5))
            elif t=="table":
                data=[[par(str(v),"headcell") for v in e["headers"]]] + [[par(str(v),"cell") for v in row] for row in e["rows"]]
                cols=[width*f for f in (e.get("widths") or [1/len(e["headers"])]*len(e["headers"]))]
                tab=Table(data,colWidths=cols,repeatRows=1,hAlign="LEFT")
                tab.setStyle(TableStyle([
                    ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#273645")),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F2F4F6")]),
                    ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#D9D9D9")),
                    ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                    ("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),
                    ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
                ]))
                story += [tab,Spacer(1,10)]
    def footer(canvas,doc):
        canvas.setFont(regular,8)
        canvas.setFillColor(colors.HexColor("#404040"))
        canvas.drawString(46,22,"Backflow Renew   CEN4010 Final Project")
        canvas.drawRightString(letter[0]-46,22,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    print(filename)
    return filename

if __name__ == "__main__":
    pages=json.loads((DOCS/"report-content.json").read_text(encoding="utf-8"))
    build_pdf(pages)
