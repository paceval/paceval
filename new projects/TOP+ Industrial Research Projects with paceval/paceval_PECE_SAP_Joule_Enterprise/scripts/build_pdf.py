"""Build the PDF from the Markdown whitepaper. ReportLab + DejaVu Sans fonts."""
import re,html
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepInFrame,Preformatted
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'docs';W,H=A4
for n,f in [('DV','DejaVuSans.ttf'),('DVB','DejaVuSans-Bold.ttf'),('DVI','DejaVuSans-Oblique.ttf'),('DVBI','DejaVuSans-BoldOblique.ttf'),('DVM','DejaVuSansMono.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
pdfmetrics.registerFontFamily('DV',normal='DV',bold='DVB',italic='DVI',boldItalic='DVBI')
NAVY=colors.HexColor('#15334B');TEAL=colors.HexColor('#087D95');GRAY=colors.HexColor('#4D6171');PALE=colors.HexColor('#EAF3F5');DARK=colors.HexColor('#192A37')
styles={
 'title':ParagraphStyle('Title',fontName='DVB',fontSize=18.4,leading=23,textColor=NAVY,spaceAfter=12),
 'sub':ParagraphStyle('Sub',fontName='DVB',fontSize=12,leading=15,textColor=TEAL,spaceBefore=7,spaceAfter=5),
 'body':ParagraphStyle('Body',fontName='DV',fontSize=10.05,leading=14.1,textColor=DARK,spaceAfter=8),
 'bullet':ParagraphStyle('Bullet',fontName='DV',fontSize=10.05,leading=14.1,textColor=DARK,spaceAfter=5,leftIndent=13,firstLineIndent=-9),
 'quote':ParagraphStyle('Quote',fontName='DVB',fontSize=10,leading=14.4,textColor=NAVY,backColor=PALE,borderPadding=7,spaceAfter=10,spaceBefore=4),
 'cell':ParagraphStyle('Cell',fontName='DV',fontSize=8.7,leading=11.6,textColor=DARK),
 'head':ParagraphStyle('Head',fontName='DVB',fontSize=8.7,leading=11.5,textColor=colors.white),
 'ref':ParagraphStyle('Ref',fontName='DV',fontSize=8.8,leading=12.1,textColor=DARK,spaceAfter=6,wordWrap='CJK'),
 'code':ParagraphStyle('Code',fontName='DVM',fontSize=8.4,leading=11.7,textColor=NAVY,backColor=PALE,borderPadding=5,spaceAfter=8)
}
CW=W-94;CH=H-104

def inline(s):
 s=html.escape(s);s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s);s=re.sub(r'(?<!\*)\*([^*]+)\*',r'<i>\1</i>',s);s=re.sub(r'`([^`]+)`',r'<font name="DVM">\1</font>',s)
 return s

def para(s,style='body'):return Paragraph(inline(s),styles[style])
def table(lines):
 data=[[c.strip() for c in l.strip().strip('|').split('|')] for l in lines];data=[data[0]]+data[2:];n=len(data[0]);
 # choose column width by typical content lengths, with capped proportional allocation
 if n==2:weights=[.40,.60]
 elif n==3:weights=[.27,.365,.365]
 elif n==4:weights=[.31,.23,.23,.23]
 elif n==5:weights=[.30,.175,.175,.175,.175]
 elif n==6:weights=[.19,.18,.12,.17,.12,.22]
 else:weights=[1/n]*n
 t=Table([[para(c,'head' if i==0 else 'cell') for c in row] for i,row in enumerate(data)],colWidths=[CW*x for x in weights],repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F2F6F8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.5,TEAL),('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor('#B1C1CA'))]));return t

def parse(sec):
 lines=sec.strip().splitlines();i=0;out=[];ref=lines[0].startswith('# References')
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line.startswith('|'):
   j=i
   while j<len(lines) and lines[j].strip().startswith('|'):j+=1
   out+=[table(lines[i:j]),Spacer(1,9)];i=j;continue
  if line.startswith('```'):
   j=i+1
   while j<len(lines) and not lines[j].startswith('```'):j+=1
   out.append(Preformatted('\n'.join(lines[i+1:j]),styles['code']));i=j+1;continue
  if line.startswith('!['):
   path=re.search(r'\(([^)]+)\)',line).group(1);im=Image(str(D/path));iw,ih=im.imageWidth,im.imageHeight;im.drawWidth=CW;im.drawHeight=CW*ih/iw;out.extend([im,Spacer(1,7)]);i+=1;continue
  if line.startswith('# '):out.append(para(line[2:],'title'))
  elif line.startswith('## '):out.append(para(line[3:],'sub'))
  elif line.startswith('> '):out.append(para(line[2:],'quote'))
  elif line.startswith('- '):out.append(para('• '+line[2:],'bullet'))
  else:out.append(para(line,'ref' if ref else 'body'))
  i+=1
 return out

def cover(c,doc):
 c.setFillColor(colors.HexColor('#08162B'));c.rect(0,0,W,H,fill=1,stroke=0)
 image=ImageReader(str(D/'assets/cover_art.png'));iw,ih=image.getSize();scale=max(W/iw,H/ih);c.drawImage(image,(W-iw*scale)/2,(H-ih*scale)/2,iw*scale,ih*scale)
 c.setFillColor(colors.HexColor('#08162B'));c.setFillAlpha(.73);c.rect(0,H-313,W,313,fill=1,stroke=0);c.setFillAlpha(1)
 c.setFillColor(colors.HexColor('#65DCE8'));c.setFont('DVB',13);c.drawString(47,H-59,'PACEVAL  /  RESEARCH WHITEPAPER')
 c.setFillColor(colors.white);c.setFont('DVB',31);c.drawString(45,H-108,'Epistemic Control');c.drawString(45,H-146,'Engine (PECE)')
 c.setFillColor(colors.HexColor('#CEE9F3'));c.setFont('DV',13.5);ys=H-183
 for line in ['Textual Mathematical Policies, Verifiable Decisions','and Reproducible Audit Evidence','for Enterprise Agentic AI | SAP Joule Pilot']:
  c.drawString(47,ys,line);ys-=21
 c.setStrokeColor(colors.HexColor('#55CBD9'));c.line(47,H-251,W-47,H-251)
 c.setFont('DVB',11);c.setFillColor(colors.white);c.drawString(47,H-273,'RESEARCH RELEASE CANDIDATE 1.2  •  13 DECEMBER 2026')
 c.setFont('DV',9);c.setFillColor(colors.HexColor('#B5D1E2'));c.drawString(47,H-292,'Publication-review draft  |  Rights and authorship to be confirmed')
 c.setFillColor(colors.HexColor('#08162B'));c.setFillAlpha(.85);c.rect(0,0,W,90,fill=1,stroke=0);c.setFillAlpha(1)
 c.setFont('DVB',14);c.setFillColor(colors.white);c.drawString(47,52,'Textual mathematics. Verified actions.')
 c.setFont('DV',12);c.setFillColor(colors.HexColor('#9BDCE5'));c.drawString(47,32,'Auditable decisions.')

def page(c,doc):
 c.setFillColor(TEAL);c.rect(0,H-5,W,5,fill=1,stroke=0)
 c.setFont('DV',8);c.setFillColor(GRAY);c.drawString(47,H-29,'PECE  /  RESEARCH RELEASE CANDIDATE 1.2');c.drawRightString(W-47,H-29,'13 DEC 2026')
 c.setStrokeColor(colors.HexColor('#CDD9DF'));c.line(47,39,W-47,39)
 c.setFont('DV',8);c.drawString(47,25,'Publication-review draft  •  Synthetic evidence and local tests');c.drawRightString(W-47,25,str(doc.page))

if __name__=='__main__':
 s=(D/'WHITEPAPER.md').read_text();sections=s.split('<!-- PAGE -->')[1:];story=[Spacer(1,1),PageBreak()]
 for i,sec in enumerate(sections):
  flow=parse(sec)
  # Measure unscaled content to report pages that require resizing.
  height=0
  for f in flow:
   w,h=f.wrap(CW,CH);height+=h+getattr(f,'getSpaceBefore',lambda:0)()+getattr(f,'getSpaceAfter',lambda:0)()
  print(i+2,round(height),sec.strip().splitlines()[0])
  story.append(KeepInFrame(CW,CH,flow,mode='shrink',hAlign='LEFT',vAlign='TOP'))
  if i<len(sections)-1:story.append(PageBreak())
 doc=SimpleDocTemplate(str(D/'PECE_Whitepaper.pdf'),pagesize=A4,leftMargin=47,rightMargin=47,topMargin=49,bottomMargin=50,title='paceval Epistemic Control Engine (PECE)',author='paceval research – publication-review draft',subject='Mathematical verification, epistemic gating and auditable enterprise AI')
 doc.build(story,onFirstPage=cover,onLaterPages=page)
