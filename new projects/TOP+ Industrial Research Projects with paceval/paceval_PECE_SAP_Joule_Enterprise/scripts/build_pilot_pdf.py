"""Standalone pilot proposal, same source as whitepaper P1-P5."""
from build_pdf import *

def pilot_cover(c,doc):
 c.setFillColor(colors.HexColor('#08162B'));c.rect(0,0,W,H,fill=1,stroke=0)
 image=ImageReader(str(D/'assets/cover_art.png'));iw,ih=image.getSize();scale=max(W/iw,H/ih);c.drawImage(image,(W-iw*scale)/2,(H-ih*scale)/2,iw*scale,ih*scale)
 c.setFillColor(colors.HexColor('#08162B'));c.setFillAlpha(.82);c.rect(0,H-330,W,330,fill=1,stroke=0);c.setFillAlpha(1)
 c.setFont('DVB',13);c.setFillColor(colors.HexColor('#65DCE8'));c.drawString(47,H-59,'PACEVAL  /  SAP PILOT PROPOSAL')
 c.setFillColor(colors.white);c.setFont('DVB',27)
 for i,line in enumerate(['Auditable Mathematical','Business Logic','for SAP Joule Agents']):c.drawString(47,H-108-i*37,line)
 c.setFont('DV',12);c.setFillColor(colors.HexColor('#CEE9F3'));c.drawString(47,H-210,'A six-week read-only procurement evaluation')
 c.setStrokeColor(colors.HexColor('#55CBD9'));c.line(47,H-241,W-47,H-241)
 c.setFont('DVB',11);c.setFillColor(colors.white);c.drawString(47,H-263,'PECE v1.2  |  13 DECEMBER 2026')
 c.setFont('DV',9);c.setFillColor(colors.HexColor('#B5D1E2'));c.drawString(47,H-283,'Proposal for discussion  |  Subject to SAP approval and IP clearance')
 c.setFillColor(colors.HexColor('#08162B'));c.setFillAlpha(.85);c.rect(0,0,W,90,fill=1,stroke=0);c.setFillAlpha(1)
 c.setFont('DVB',14);c.setFillColor(colors.white);c.drawString(47,52,'Define in mathematics. Verify before execution.')
 c.setFont('DV',12);c.setFillColor(colors.HexColor('#9BDCE5'));c.drawString(47,32,'Audit at any time.')

s=(D/'SAP_JOULE_PILOT.md').read_text();sections=s.split('<!-- PAGE -->')[1:]
refs=(D/'WHITEPAPER.md').read_text().splitlines();sections+=['# References | SAP public documentation\n\n'+ '\n\n'.join(l for l in refs if re.match(r'^\[(1[6-9]|2[0-5])\]',l))+'\n\nPublic documentation checked 13 December 2026. Source links and tenant capabilities must be revalidated before integration. No SAP endorsement or live integration is claimed.']
story=[Spacer(1,1),PageBreak()]
for i,sec in enumerate(sections):
 story.append(KeepInFrame(CW,CH,parse(sec),mode='shrink',hAlign='LEFT',vAlign='TOP'))
 if i<len(sections)-1:story.append(PageBreak())
doc=SimpleDocTemplate(str(D/'SAP_JOULE_PILOT.pdf'),pagesize=A4,leftMargin=47,rightMargin=47,topMargin=49,bottomMargin=50,title='Auditable Mathematical Business Logic for SAP Joule Agents',author='paceval research – pilot proposal')
doc.build(story,onFirstPage=pilot_cover,onLaterPages=page)
