from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from pathlib import Path
import re
for code,name in [('T','Serif'),('B','Sans-Bold'),('R','Sans')]:
    fm.registerFont(TTFont(code,'/usr/share/fonts/truetype/dejavu/DejaVu'+name+'.ttf'))
pages=Path('manuscript.md').read_text().strip().split('\n---\n')
c=Canvas('Discovery-Deadlines.pdf',pagesize=(612,792),invariant=1)
c.setTitle('When discovery deadlines conflict')
c.setAuthor('OncoLens research draft')
ink='#172E40';teal='#006A62';ginger='#994124'
def text(x,y,val,font='T',size=10,color=ink):
    assert x+fm.stringWidth(val,font,size)<574,(val,x,size)
    c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,792-y,val)
def rule(y):
    c.setStrokeColor(HexColor('#B8CFCD'));c.setLineWidth(.65);c.line(48,792-y,564,792-y)
for no,page in enumerate(pages,1):
    title=page.splitlines()[0][2:]
    c.bookmarkPage(str(no));c.addOutlineEntry(title,str(no))
    text(48,35,'ONCOLENS   /   SEARCH THEORY', 'B',9,teal)
    text(404,35,'RESEARCH DRAFT     /     2026', 'R',9)
    rule(46);rule(744)
    text(48,765,'When discovery deadlines conflict','R',9,teal)
    text(521,765,f'{no:02}   /   {len(pages):02}','B',9)
    def flow(scale,draw=False):
        y=68
        for line in page.splitlines():
            if not line:continue
            title=line.startswith('# '); heading=line.startswith('## '); eq=line.startswith('> ')
            s=re.sub(r'^(##? |> )','',line)
            if eq:s=re.sub(r' +(?=\(\d\)$)','      ',s)
            font='B' if title or heading else 'R' if eq else 'T'
            size=(24 if title and no==1 else 19 if title else 12 if heading else 11.1 if eq else 10.9)*scale
            if title or heading:y+=4
            rows=simpleSplit(s,font,size,491 if eq else 516)
            if eq and draw:
                c.setFillColor(HexColor('#EAF4F2'))
                c.rect(48,792-y-9-len(rows)*size*1.44,516,12+len(rows)*size*1.44,stroke=0,fill=1)
            if eq:y+=3
            for t in rows:
                y+=size*1.39
                if draw:text(59 if eq else 48,y,t,font,size,teal if heading or eq else ink)
            y+=12 if eq else 8
        return y
    sc=1.05
    while flow(sc)>732:sc-=.005
    print(no,round(sc,3),round(flow(sc,True)))
    c.showPage()
c.save()
