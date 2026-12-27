"""Regenerate the figure from results.json. Requires reportlab."""
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
c=Canvas('frontier.pdf',pagesize=(460,118),invariant=1)
data=json.load(open('results.json'))
X=lambda b:28+24.5*b
Y=lambda n:17+.97*n
teal='#006B64'
ink='#132F41'
rust='#A13E1B'
def line(x,y,a,b,col,w=0.55):
    c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,y,a,b)
def label(x,y,text,col=ink,bold=False,size=9):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(col));c.drawCentredString(x,y,str(text))
for v in (20,40,60,80,92):
    line(23,Y(v),450,Y(v),rust if v==92 else '#CCD5D8')
    label(12,Y(v)-3,v,rust if v==92 else ink)
for b,n in enumerate(data['ceilings']['identity'][:-1]):
    x,y=X(b),Y(n)
    col=rust if b in (3,14) else teal
    line(x,28,x,y,col,1.3)
    c.setFillColor(HexColor(col)); c.circle(x,y,3.3,fill=1,stroke=0)
    label(x,16,b,col,b in (3,14))
label(238,2,'Maximum false alarms on 270 normal cycles',ink,True)
label(X(3),Y(74)+5,'74',rust,True)
label(X(14),Y(92)+5,'92',rust,True)
c.save()
