#!/usr/bin/env python3
"""Rebuild the V0.8 English scientific PDF and original-data-derived diagrams.

Only actual archived FE values and separately verified original-SDK results are
used in quantitative plots. The title image is conceptual, not a CT scan. Earlier physician-oriented synthetic illustrations are restored as explanatory figures and their in-image labels are translated to English for the present release.
No external fonts, binaries or patient data are redistributed.
"""
from __future__ import annotations
import json, math, sys, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures'
DOC=ROOT/'paceval_Fracture_Load_Stability_Whitepaper_EN.pdf'
FIG.mkdir(exist_ok=True,parents=True)
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Image, Spacer, PageBreak, KeepTogether
from reportlab.lib.utils import ImageReader

FONTDIR=Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('Research',str(FONTDIR/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('ResearchBold',str(FONTDIR/'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFontFamily('Research',normal='Research',bold='ResearchBold')
NAVY='#102a3a'; BLUE='#0d6678'; AQUA='#0a9ba8'; ORANGE='#f0a155'; PALE='#e8f4f4'; DARK='#182d39'
MARGIN=44

R=json.loads((ROOT/'results/multiaxial_audit_v07.json').read_text())
T=json.loads((ROOT/'results/tinc_validation_v08.json').read_text())
S=json.loads((ROOT/'results/geometry_sensitivity.json').read_text())
M=json.loads((ROOT/'results/mixed_load_small_mesh_v08.json').read_text())


def chart_setup(ax):
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.14)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9)


def create_figures():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10})
    # All quantitative data is from the archived original FE-derived values.
    names=['Shear X','Shear Y','Axial Z','Bend X','Bend Y','Torsion Z']
    delta=np.array(R['relative_change_percent'])
    fig,ax=plt.subplots(figsize=(8,3.8))
    bars=ax.bar(range(6),delta,color=[ORANGE if d<0 else AQUA for d in delta],width=.63)
    ax.axhline(0,color=NAVY,lw=1)
    ax.set_xticks(range(6),names)
    ax.set_ylabel('B vs. A stiffness [%]')
    ax.set_ylim(-28,88)
    chart_setup(ax)
    for b,d in zip(bars,delta):
        ax.annotate(f'{d:+.1f}%',(b.get_x()+b.get_width()/2,d),ha='center',va='bottom' if d>=0 else 'top',fontsize=9,xytext=(0,5 if d>=0 else -5),textcoords='offset points')
    fig.tight_layout();fig.savefig(FIG/'v08_six_axis_change_en.png',dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(8,3.8))
    x=np.arange(6);w=.36
    ax.bar(x-w/2,np.ones(6),w,label='Model A = 1.0',color='#8baab6')
    bars=ax.bar(x+w/2,R['six_ratios_B_to_A'],w,label='Model B / Model A',color=AQUA)
    ax.set_xticks(x,names);ax.set_ylabel('Relative single-axis stiffness')
    ax.set_ylim(0,2.0);ax.legend(frameon=False,loc='upper left',ncol=2)
    chart_setup(ax)
    fig.tight_layout();fig.savefig(FIG/'v08_relative_stiffness_en.png',dpi=180);plt.close(fig)

    meshes=[1728,10368,31104,55296]
    vtrs=[.997952834,.863489883,.839626213,.830114389]
    fig,ax=plt.subplots(figsize=(8,3.5));ax.plot([f'{m:,}' for m in meshes],vtrs,'o-',color=BLUE,lw=2.2,ms=7)
    ax.axhline(.845,linestyle='--',color=ORANGE,label='Published test-group mean (not per specimen)')
    ax.set_xlabel('Synthetic mesh tetrahedra');ax.set_ylabel('VTR [Nm²/degree]')
    ax.legend(frameon=False,fontsize=9);chart_setup(ax)
    fig.tight_layout();fig.savefig(FIG/'v08_mesh_en.png',dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(7.1,3.8));ax.set_aspect('equal')
    # Synthetic annulus and two-zone callus schematic, not real CT.
    th=np.linspace(0,2*np.pi,550)
    xs=np.linspace(-13,13,420);ys=np.linspace(-13,13,420)
    X,Y=np.meshgrid(xs,ys)
    RR=np.hypot(X,Y);TT=np.mod(np.arctan2(Y,X),2*np.pi)
    Z=np.where(TT<1.5*np.pi,950,400)+160*(RR-4)/8
    Z=np.ma.masked_where((RR<4)|(RR>12),Z)
    cmap=plt.get_cmap('viridis').copy();cmap.set_bad('white')
    ax.imshow(Z,origin='lower',extent=(-13,13,-13,13),cmap=cmap,vmin=350,vmax=1200)
    ax.plot(12*np.cos(th),12*np.sin(th),color=NAVY,lw=1.5)
    ax.plot(4*np.cos(th),4*np.sin(th),color=NAVY,lw=1)
    ax.set_xlim(-14,14);ax.set_ylim(-13,13);ax.set_xlabel('x [mm]');ax.set_ylabel('y [mm]')
    ax.set_title('Illustrative two-zone fracture cross-section (synthetic)',fontsize=11)
    fig.tight_layout();fig.savefig(FIG/'v08_geometry_en.png',dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(10,2.8));ax.axis('off')
    boxes=[('Synthetic 3D FE','geometry + K'),('Host equilibrium','Kred, C, U'),('Persistent paceval','explicit W, scores, TINC'),('Independent audit','reference + hashes')]
    w=.213
    for i,(l1,l2) in enumerate(boxes):
        x0=.02+i*.252
        ax.add_patch(FancyBboxPatch((x0,.24),w,.52,boxstyle='round,pad=.02',facecolor=PALE,edgecolor=AQUA,lw=1.6))
        ax.text(x0+w/2,.56,l1,ha='center',va='center',fontsize=12,fontweight='bold',color=NAVY)
        ax.text(x0+w/2,.38,l2,ha='center',va='center',fontsize=9,color=DARK)
        if i<3:ax.annotate('',xy=(x0+.25,.50),xytext=(x0+w+.018,.50),arrowprops={'arrowstyle':'->','lw':1.6,'color':BLUE})
    fig.savefig(FIG/'v08_pipeline_en.png',dpi=180,bbox_inches='tight');plt.close(fig)

    fig,ax=plt.subplots(figsize=(6.8,4.0));ax.axis('off')
    labels=['Fx','Fy','Fz','Mx','My','Mz'];n=6
    ax.set_xlim(0,7);ax.set_ylim(0,7)
    for i in range(6):
        ax.text(.95,5.75-i,labels[i],ha='right',va='center',fontsize=12,color=NAVY)
        ax.text(1.5+i,6.45,labels[i],ha='center',va='center',fontsize=12,color=NAVY)
        for j in range(6):
            c=PALE if i==j else '#f7f0e5'
            ax.add_patch(Rectangle((1.17+j,5.46-i),.65,.65,facecolor=c,edgecolor='white'))
            ax.text(1.5+j,5.79-i,'Cii' if i==j else '?',ha='center',va='center',fontsize=12,color=BLUE if i==j else '#9c6a37')
    ax.text(3.55,-.03,'Only diagonal reciprocals archived; off-diagonal compliance not supplied',ha='center',fontsize=10,color=NAVY)
    fig.savefig(FIG/'v08_compliance_en.png',dpi=165,bbox_inches='tight');plt.close(fig)

    fig,ax=plt.subplots(figsize=(9,3.0));ax.axis('off');ax.set_xlim(0,10);ax.set_ylim(0,3)
    cards=[('Whole-graph TINC','original SDK','16/16 checks'),('8 additive TINC graphs','same original SDK','16/16 checks'),('Fault handling','SDK 142 / 143','rejected')]
    for i,(a,b,c) in enumerate(cards):
        x=.25+i*3.25
        ax.add_patch(FancyBboxPatch((x,.45),3.0,2.0,boxstyle='round,pad=.12',facecolor=PALE,edgecolor=AQUA,lw=2))
        ax.text(x+1.5,1.96,a,ha='center',fontsize=11,fontweight='bold',color=NAVY)
        ax.text(x+1.5,1.36,b,ha='center',fontsize=10,color=BLUE)
        ax.text(x+1.5,.87,c,ha='center',fontsize=14,color=NAVY)
    fig.savefig(FIG/'v08_tinc_verification_en.png',dpi=180,bbox_inches='tight');plt.close(fig)


# Type scale and consistent paper styles.
SHEET=getSampleStyleSheet()
styles={
 'h1': ParagraphStyle('H1',fontName='ResearchBold',fontSize=19.5,leading=24,textColor=HexColor(NAVY),spaceAfter=9),
 'subtitle':ParagraphStyle('subtitle',fontName='Research',fontSize=10.4,leading=15,textColor=HexColor(BLUE),spaceAfter=12),
 'h2': ParagraphStyle('H2',fontName='ResearchBold',fontSize=11.2,leading=16,textColor=HexColor(BLUE),spaceBefore=9,spaceAfter=4),
 'p': ParagraphStyle('P',fontName='Research',fontSize=9.1,leading=14.2,textColor=HexColor(DARK),spaceAfter=8),
 'small': ParagraphStyle('Small',fontName='Research',fontSize=8.1,leading=11.6,textColor=HexColor(DARK),spaceAfter=7),
 'caption': ParagraphStyle('Caption',fontName='Research',fontSize=7.6,leading=10.5,textColor=HexColor('#5b6d75'),spaceBefore=3,spaceAfter=8),
 'table': ParagraphStyle('Tbl',fontName='Research',fontSize=7.8,leading=10.8,textColor=HexColor(DARK)),
 'thead': ParagraphStyle('Head',fontName='ResearchBold',fontSize=7.6,leading=10.2,textColor=colors.white),
 'eq':ParagraphStyle('Eq',fontName='Research',fontSize=10.7,leading=17,textColor=HexColor(NAVY),spaceAfter=11,leftIndent=18),
 'big':ParagraphStyle('Big',fontName='ResearchBold',fontSize=29,leading=36,textColor=colors.white,spaceAfter=8),
 'cover':ParagraphStyle('Cover',fontName='Research',fontSize=13.1,leading=21,textColor=colors.white,spaceAfter=12),
}


def P(txt,sty='p'):
    return Paragraph(txt,styles[sty])


def table(rows,widths=None):
    width=A4[0]-2*MARGIN
    widths=widths or [width/len(rows[0])]*len(rows[0])
    data=[[P(str(c),'thead' if i==0 else 'table') for c in r] for i,r in enumerate(rows)]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),HexColor(NAVY)),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[HexColor('#f0f7f7'),colors.white]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
        ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
        ('LINEBELOW',(0,0),(-1,0),.5,HexColor(BLUE)),
    ]))
    return t


def figure(name,caption,width=480,maxheight=260):
    from PIL import Image as PILImage
    f=FIG/name
    iw,ih=PILImage.open(f).size
    s=min(width/iw,maxheight/ih)
    return [Image(str(f),width=iw*s,height=ih*s,hAlign='CENTER'),P(caption,'caption')]


def para(txt): story.append(P(txt))
def small(txt): story.append(P(txt,'small'))
def h2(txt): story.append(P(txt,'h2'))
def fig(name,caption,width=480,maxheight=245):story.append(KeepTogether(figure(name,caption,width,maxheight)))
def tab(rows,widths=None):story.append(table(rows,widths))
def eq(txt):story.append(P(txt,'eq'))

def section(title,tag):
    story.append(PageBreak())
    story.append(P(title,'h1'))
    story.append(P(tag,'subtitle'))


def make_background(c,doc):
    w,h=A4
    c.saveState()
    if doc.page==1:
        c.drawImage(ImageReader(str(FIG/'cover_v07_engineering.png')),0,0,width=w,height=h,mask='auto',preserveAspectRatio=False)
        c.setFillColor(HexColor(NAVY));c.setFillAlpha(.51);c.rect(0,0,w,h,fill=1,stroke=0)
        c.setFillAlpha(1.0)
        c.setFillColor(HexColor(AQUA));c.rect(0,0,9,h,stroke=0,fill=1)
    else:
        c.setFillColor(HexColor('#fdfefe'));c.rect(0,0,w,h,stroke=0,fill=1)
        c.setFillColor(HexColor(NAVY));c.rect(0,h-39,w,39,stroke=0,fill=1)
        c.setFont('ResearchBold',8);c.setFillColor(colors.white)
        c.drawString(MARGIN,h-25,'PACEVAL  /  FRACTURE LOAD STABILITY  /  RESEARCH V0.8.3')
        c.setStrokeColor(HexColor('#dde6e8'));c.line(MARGIN,45,w-MARGIN,45)
        c.setFont('Research',7.4);c.setFillColor(HexColor('#526773'))
        c.drawString(MARGIN,31,'Nonclinical research · original SDK numerical audit · no safe-load prediction')
        c.drawRightString(w-MARGIN,31,str(doc.page))
    c.restoreState()


def build():
    create_figures()
    from render_medical_figures_en import main as regenerate_clinical_figures
    regenerate_clinical_figures()
    global story
    story=[]
    story.extend([Spacer(1,105),P('PACEVAL / COMPUTATIONAL BIOMECHANICS','cover'),Spacer(1,20),
                  P('Auditable Fracture<br/>Load Stability','big'),
                  P('Multi-axis mechanics, original paceval graphs,<br/>TINC numerical evidence and a validation roadmap','cover'),
                  Spacer(1,130),P('Research release V0.8.3  |  14 December 2026','cover'),
                  P('Synthetic finite-element mechanics only.<br/><b>NOT a clinical load-clearance or fracture-strength system.</b>','cover')])

    section('Executive research summary','01 / Scientific findings and limits')
    para('This release provides an auditable bridge between synthetic six-axis linear-elastic fracture mechanics and the original paceval Mathematical Engine. Two historical models fitted to the same virtual torsional rigidity still differ in shear, axial and bending response. V0.8 verifies the associated mathematical expressions with an authentic user-supplied paceval 4.25 Developer library, including TINC on long polynomial functions.')
    fig('v08_pipeline_en.png','Exact division of responsibilities: the host solves the original FE model and the real paceval SDK evaluates the persistent mathematical functions.',maxheight=150)
    tab([['Evidence','What is established'],['Archived FE','Synthetic geometry, group-mean fitting, frozen FE matrices; no new whole-model solve in this release.'],['Native numerical verification','20 independent formulas and their 20 TINC intervals; 16 long-polynomial fixed input vectors in whole and split TINC mode.'],['Not established','Actual bone failure thresholds, real patient-specific CT validation, clinical benefit or safe weight bearing.']],[120,387])
    h2('Primary conclusion')
    para('Equal virtual torsion is not a unique mechanical identifier for the remaining axes in this particular synthetic model family. Clinical incremental benefit is a future hypothesis, not a conclusion of this experiment.')

    section('Clinical motivation without clinical claims','02 / The research question')
    para('Anatomical healing on images, actual mechanical strength and readiness for physical activity are different quantities. CT-based virtual torsion is already a useful area of experimental investigation. This project examines whether explicit and independently testable multiaxial mechanical functions could add information beyond one scalar torsional test.')
    h2('What a useful future tool would require')
    tab([['Scientific task','Necessary evidence'],['Estimate stiffness','Paired calibrated CT, reference frame, mesh, material assignments, fixture and measured directional stiffness.'],['Estimate failure','Actual force-displacement/torque-angle curves to first yield and maximum destructive load on the same samples.'],['Quantify uncertainty','Material, geometry, segmentation, load, model, observation and numerical uncertainty separately.'],['Clinical translation','Independent approval, predefined clinical outcomes and regulatory assessment, not an extrapolation from synthetic graphs.']],[132,375])
    para('No patient is to be mobilized earlier, loaded experimentally or advised to abandon protective devices on the basis of the present prototype.')
    section('Fracture, fixation and callus: educational view','02A / A physician-oriented concept illustration')
    para('The following illustration explains the morphology of a healing fracture and its callus in clinical terms. It is composed from the earlier educational artwork, with the original German labels removed and the explanatory text rewritten in English. It is <b>not a CT image</b>, specimen reconstruction, actual patient case, calculated stress field or validation of implant mechanics.')
    fig('cover.jpg','Physician-oriented illustration of a fracture gap, an osteosynthesis plate and callus formation. Fixation and screw contact are NOT represented in the current V0.8 FE model.',maxheight=420)

    section('Evidence hierarchy and research integrity','03 / Separate published, archived, newly verified and open')
    tab([['Label','Interpretation'],['PUBLISHED','Externally reported values linked by permanent DOI; not owned measured data.'],['RUN-ARCHIVED','Previously completed synthetic FE calculations, kept unchanged and attributed to their original release.'],['RUN-NATIVE-V08','The original SDK was actually invoked during this release with hash-identified library binary.'],['TEST-V08','Independent numerical cross-checks, invalid-input tests and simulated error injection.'],['OPEN','Unresolved physical units, specimen data, nonlinear failure, model bias and validation.']],[115,392])
    h2('No silent substitutions')
    para('A Python reference may judge a paceval calculation, but is never reported as a successful original-SDK computation. When the original SDK indicates an untrusted interval or invalid domain, the calculation must fail closed unless a provably equivalent additive decomposition can be verified with new SDK computation handles.')

    section('Mechanical loading: basic directions','04 / Compressive, tensile, bending, torsional and shear loads')
    tab([['Mode','Load unit','Response unit','What it means'],['Shear X / Y','N','mm','Relative cross-section translation and off-axis shear.'],['Axial Z','N','mm','Tension or compression along the model bone axis.'],['Bending X / Y','Nmm','rad','Moment-induced bending in two independent orientations.'],['Torsion Z','Nmm','rad','Rotation about the longitudinal bone axis.']],[105,76,105,221])
    para('The source illustrations visualize load directions only; real activities create combinations of forces and moments. They should never be interpreted as recommendations for safe individual loading.')

    section('Axial compression and axial tension','04A / Two opposite longitudinal load directions')
    fig('loads1_axial_en.png','Compression and tension along the bone long axis. Reconstructed from the original physician-oriented artwork with new, fully English typography. Examples are illustrative only.',maxheight=375)
    para('The current linear-elastic model calculates a response for specified load vectors; it does not determine whether an individual can safely walk or lift an object.')

    section('Bending and torsion','04B / Bending moments and rotation about the longitudinal axis')
    fig('loads1_bending_torsion_en.png','Bending generates opposite stress signs across a section, while torsion produces shear stress. Schematic illustration, not a measured patient load case.',maxheight=375)
    para('The virtual torsional rigidity (VTR) used later in the report is one mechanical observable, not a universally sufficient characterization of fracture strength.')

    section('Shear and impact loading','04C / Transverse relative motion and rapid loading')
    fig('loads2_shear_impact_en.png','Shear and impact illustrated with the original medical artwork and readable English labels. The present FE results do not validate actual impact-induced fracture or implant failure.',maxheight=375)

    section('Repeated loading and six-axis mechanics','04D / Fatigue is not inferred from a single elastic stiffness')
    fig('loads2_cyclic_en.png','Repeated loading can require cyclic material, fatigue and loading-history evidence that is absent from the present V0.8 elastic validation.',maxheight=222)
    fig('v08_relative_stiffness_en.png','The archived two synthetic models have different directional single-axis stiffnesses even when separately fitted to the same torsional reference. Values are archived FE-derived, not patient measurements.',maxheight=250)
    para('Simultaneous forces and moments interact through off-diagonal compliance coefficients. Six independent single-axis stiffnesses alone do not generally specify the energy under combined loading.')

    section('Synthetic fracture geometry','05 / No patient CT, no living-specimen inference')
    para('The original FE model is an annular, tubular tibia-like structure of 60 mm total length, 4 mm internal radius and 12 mm external radius. Synthetic fracture gaps of 3, 10 and 17 mm, angular hard-callus bridge coverage and radial density changes define model variants. Poisson ratio is fixed at 0.3 under isotropic linear elasticity.')
    fig('v08_geometry_en.png','Illustrative annular density and two-zone geometry, generated from the model assumptions, not from an actual CT acquisition.',maxheight=280)
    h2('Physics not yet included')
    para('No segmented patient anatomy, implant contact, fixation load sharing, screw geometry, soft-tissue interaction, actual strain-rate-dependent tissue failure, anisotropy, mixed-mode crack propagation or mesh objective nonlinear damage is validated in this release.')

    section('Two-zone callus: synthetic cross-sectional model','05A / An enlarged material-classification illustration')
    para('This higher-resolution diagram follows the earlier V0.6 analytic synthetic density rule and does not use a patient CT. The left panel shows the assumed density field; the right panel shows its two-class threshold at 825 mgHA/cm³. This threshold is an experimental parameter choice, not a universal biological boundary.')
    fig('v06_callus.png','Synthetic fracture-gap density [mgHA/cm³], shown beside the corresponding illustrative soft/hard-callus segmentation. Generated from a known analytic rule, not from measured tissue.',maxheight=310)

    section('Material assignment and unresolved units','06 / Density-modulus relation needs independent reconciliation')
    eq('rho = c0 + c1 * HU')
    eq('E = Esoft (rho &lt; cutoff); otherwise E = alpha * c * rho * (1 - gap + gap * beta)')
    para('The historical code evaluates c = 10.225 for rho expressed in mgHA/cm³. The relevant published 2022 source numerically prints 10225 while stating a density unit that, if interpreted directly as mgHA/cm³, differs by a factor of 1000. Whether the published formula employs a different implicit density scale remains unresolved. The numerical fit coefficient alpha also absorbs global geometry and scale.')
    tab([['Esoft [MPa]','Density cutoff [mgHA/cm³]'],['0.5','610'],['5','625'],['50','665'],['500','825']],[220,287])
    para('The historical fitting factors remain preserved; they must not be interpreted as confirmed tissue constitutive parameters, nor changed by an unreported unit conversion.')

    section('Finite-element equilibrium and reduction','07 / What the host computes')
    eq('K = sum_e  V_e * (B_e)^T * D_e * B_e')
    eq('Kred = U^T * K * U     C = (Kred)^(-1)     q = C * F')
    para('The original host uses sparse SciPy operations to assemble and solve the interior mechanical equilibrium, enforce the idealized boundary conditions and compute a condensed six-by-six generalized stiffness. The displacement map U lifts the six generalized proximal coordinates back to all nodal degrees of freedom.')
    h2('Single-axis stiffness')
    eq('k_j = 1 / C_jj    (remaining reaction-force components set to zero)')
    para('This differs from simply reading the diagonal elements of Kred. The latter corresponds to a different constraint on the other generalized displacements. The research comparison consistently uses the compliance-based convention.')

    section('Boundary conditions and virtual torsion','08 / Dimensional consistency and comparability')
    para('Distal nodes are fixed. The proximal end is constrained to an idealized rigid cross-section with translations and rotations. All six generalized reaction forces are independently defined. The calculation of effective torsional stiffness leaves the other generalized reaction-force components zero, though the underlying cross-section assumption still differs from a detailed experimentally mounted specimen.')
    eq('VTR = k_torsion * L * 10^(-6) * pi / 180     with L = 60 mm')
    para('Here k_torsion has units Nmm/rad and the VTR result is reported in Nm²/degree. Different fixture compliance, orientation, full constraint of other degrees of freedom, or anatomical axes can change the measured quantity, so none may be silently altered between comparisons.')
    fig('v08_pipeline_en.png','The numerical audit is downstream of a separately solved FE equilibrium; the SDK graph does not replace the original mechanical solver.',maxheight=160)

    section('Published ovine group observations','09 / External physical reference, not a per-specimen test')
    tab([['Published mechanical group','n','Mean VTR [Nm²/degree]','SD'],['Intact','20','1.180','0.187'],['Healing / training','17','0.855','0.279'],['Healing / test','16','0.845','0.264']],[210,54,170,73])
    para('The displayed data are external physical group measurements from the DOI-linked 2022 study. Individual corresponding CT volumes and measured test curves were not obtained. The historical synthetic model was fitted to the healing-training average; closeness to the test-group average is not an individual validation or evidence of predictive calibration.')
    para('The original study investigated several soft-callus moduli and density thresholds. These parameter hypotheses and the current synthetic boundary conditions need exact material and geometric replication before any direct quantitative reproduction claim.')

    section('Archived mesh refinement and calibration','10 / Global VTR trend is not local stress convergence')
    fig('v08_mesh_en.png','Four archived synthetic mesh levels, ending in 55,296 tetrahedra. The orange line is the published held-out group mean, not an individual specimen target.',maxheight=255)
    tab([['Mesh tetrahedra','Archived modeled VTR'],['1,728','0.997952834'],['10,368','0.863489883'],['31,104','0.839626213'],['55,296','0.830114389']],[234,273])
    para('The final change between the two finest listed meshes is about 1.13% in the global VTR measure. Local principal stresses, damage localization or failure loads have not been independently proven mesh-converged. The finest mesh does not have a physically verified fracture morphology.')

    section('Two models with equal torsion','11 / Constructive identifiability counterexample')
    tab([['Feature','Synthetic Model A','Synthetic Model B'],['Fracture gap','3 mm','17 mm'],['Hard bridge angular fraction','0.50','0.75'],['Soft-callus modulus','5 MPa','500 MPa'],['Density cutoff','625 mgHA/cm³','825 mgHA/cm³'],['Fitted beta','~1.754','~0.971'],['Virtual torsional rigidity','~0.855 Nm²/degree','~0.855 Nm²/degree']],[190,158,159])
    para('Both models were matched to the same externally published torsional training average by adjusting a nuisance factor. This is a deliberately constructed non-uniqueness example. Multiple model inputs change together, so no isolated causal parameter effect or subject-specific physiological interpretation follows.')
    h2('What was actually carried forward')
    para('The archived six stiffness values for each model, not patient strength measurements or new FE solutions, provide all inputs to the V0.7/V0.8 mathematical audit.')

    section('All six mechanical responses','12 / The strongest concrete research observation')
    fig('v08_six_axis_change_en.png','Direction-dependent stiffness change from the exact archived synthetic model A/B vectors. Negative bars demonstrate that neither model dominates all directions.',maxheight=255)
    tab([['Mode','B / A','Change'],['Shear X','0.9084','-9.16%'],['Shear Y','1.4332','+43.32%'],['Axial Z','1.4121','+41.21%'],['Bending X','1.6792','+67.92%'],['Bending Y','0.8880','-11.20%'],['Torsion Z','1.0000','0.00%']],[200,145,162])
    para('A scalar matching VTR cannot identify these five remaining directional responses within the synthetic model family. This observation does not imply a proven diagnostic or clinical advantage over VTR.')

    section('Single-axis energy versus mixed loading','13 / Beware missing off-diagonal compliance')
    eq('W_j = (F_j)^2 / (2 * k_j)     (one nonzero external load component)')
    eq('W_mixed(F) = 1/2 * F^T * C * F')
    para('The twelve new one-axis paceval formulas are algebraically equivalent to half the square of a single applied force or moment multiplied by its compliance. Mixed-load energy, however, requires the entire C matrix and therefore the cross terms F_i*C_ij*F_j. The archived `additional.json` contains the six diagonal reciprocal-compliance values only; no off-diagonal entries are available to this audit.')
    fig('v08_compliance_en.png','Conceptual 6x6 compliance diagram; question marks intentionally represent unavailable off-diagonal data, not measured zeros.',maxheight=245)
    para('NEW independent V0.8 1,728-tetrahedron synthetic FE case: the full six-by-six compliance is exported and two genuine paceval TINC graphs separately evaluate mixed force and displacement energies. At the illustrative mixed loading, complete energy is 13.051005 Nmm versus 13.435994 Nmm if all coupling terms are discarded. The eight original-SDK TINC references per graph were enclosed. This new FE case is not the archived A/B pair; no real fracture-site load is inferred.')

    section('Failure-onset index: a mathematical hypothesis','14 / No prediction of actual bone fracture')
    eq('J = sum_j[(max(sj,0)/St)^2 + (min(sj,0)/Sc)^2] + [(smax-smin)/(2*Ss)]^2')
    eq('lambda_index = 1 / sqrt(max_e J_e)')
    para('The historical code uses eigenvalues of a symmetric stress tensor to obtain direction-invariant principal stresses. Its dimensionless stress index depends on three hypothetical tensile/compressive/shear strengths without independently measured calibration. Scaling these strengths rescales the onset factor even when the stiffness remains unchanged.')
    para('The expression cannot describe actual crack initiation, energy dissipation, unstable propagation, maximum destructive load, implant breakage or a safe patient weight-bearing limit. Earlier nonlinear damage/cohesive prototypes are not coupled to this V0.6 material model and have not been independently revalidated here.')

    section('Persistent paceval mathematical graphs','15 / Explicit equations, traces and independent solvers')
    eq('W(q) = 1/2 * q^T * Kred * q  =  sum_e 1/2 * q^T * Q_e * q')
    para('The archived FE-derived energy expressions contain 21 unique quadratic monomials per tetrahedron. Each block contains up to 200 tetrahedral contributions, stored as unambiguous readable text. This directly supports scientific audit, source-diff review, SHA-256 integrity and independently computed mechanical energy comparisons.')
    tab([['Output','Traceability'],['data/paceval_graphs.zip: functions/*.txt','Original 221 documented mathematical expression files with immutable historical hashes.'],['data/paceval_graphs.zip: functions/*manifest.json','Formula files, ordered variables, hash digests and TINC status.'],['data/paceval_graphs.zip: audit_v07_functions/*.txt','20 additional named ratio, one-axis energy and composite audit functions.'],['results/*.json','Archived synthetic FE values and distinct new native-SDK validation evidence.']],[194,313])
    para('The original SDK computes the formula values, but does not independently supply the original material field, FE mesh or sparse mechanical solution in this project.')

    section('The 20 new multi-axis paceval expressions','16 / Original SDK execution directly verified')
    tab([['Formula family','Count','Expression structure'],['Stiffness ratios','6','ratio_j = kB_j / kA_j'],['Model A single-axis energies','6','W_Aj = F_j² / (2 * kA_j)'],['Model B single-axis energies','6','W_Bj = F_j² / (2 * kB_j)'],['Matched VTR difference','1','vB - vA'],['Non-torsion spread','1','sqrt(sum_j=0..4 (ratio_j - 1)²)']],[185,53,269])
    h2('What was tested')
    para('Twenty real computation handles were created with the authentic paceval library and evaluated using its multiple-computation batch API. Independent Python arithmetic agreed for all twenty values. A second native SDK pass created TINC-enabled handles for the same twenty formulas, and all twenty independent mathematical references fell between the corresponding SDK lower and upper bounds.')
    para('The scientific meaning is limited to the exact archived numerical inputs; neither a new FE prediction nor an actual patient biomechanics test was performed.')

    section('TINC on an archived long FE energy formula','17 / Whole-expression native arithmetic, fixed input points')
    fig('v08_tinc_verification_en.png','V0.8 numerical verification status, not a measure of solver speed or clinical validity.',maxheight=190)
    para('A preserved 113,102-character energy expression contains 4,200 quadratic monomial terms. The original shared library was invoked with TINC enabled at sixteen deterministic, finite six-component displacement vectors, including zero and signed single-axis values. The native whole-formula intervals enclosed all sixteen independent reference values obtained from a separate summation.')
    h2('Limits of the claim')
    para('These intervals bound the numerical evaluation at the tested inputs, subject to the SDK TINC implementation. They do not address material parameters, CT noise, FE discretization error, nonlinear damage, biological healing, or measurement uncertainty.')

    section('Safe additive-block TINC recovery','18 / Mathematical equivalence plus outward rounding')
    eq('E(x) = sum_(j=1..200) e_j(x) = sum_(b=1..8) E_b(x)')
    eq('I_total = outward_sum_b ( [L_b, U_b] )')
    para('The long formula is a top-level sum of complete element contributions. The new validation also evaluated eight independently constructed 25-element TINC subgraphs with the authentic SDK. Each subgraph yields native lower/upper bounds. The Python wrapper combines only these trusted endpoints, with `math.nextafter` rounding outward on every addition. All sixteen independent reference values were enclosed by the resulting total intervals.')
    para('The additive proof is specific: splitting at a plus sign inside a nested function, rewriting a subtraction, distributing a nonlinear function over a sum, or partitioning a domain error would not preserve the model. The implementation therefore recognizes only exact top-level sums, rejects malformed formulae and stops on a failed atomic addend.')

    section('Archived V0.5 FE tissue regions','18A / Replotted directly from archived tetrahedron data')
    para('For clarity, these plots are newly rendered from the <b>actual archived V0.5 mesh.npz and summary.json arrays</b>. No simulated coordinates or hand-traced curve points are substituted. The V0.5 damage mechanics are historically separate from the V0.8 linear-elastic validation and are not coupled to its material model.')
    fig('mesh_tissue_en.png','Actual archived V0.5 synthetic tetrahedron centroids categorized by model tissue region. No patient segmentation or clinical specimen.',maxheight=445)

    section('Archived V0.5 exploratory damage field','18B / Existing synthetic values, clearer figure')
    fig('mesh_damage_en.png','Archived exploratory damage variable at maximum prescribed compression displacement. Plotted from the original V0.5 mesh state, not a newly validated failure surface.',maxheight=445)
    para('These historic results do not demonstrate mesh-objective crack propagation or a patient-specific destructive failure limit.')

    section('Archived V0.5 force-displacement response','18C / Existing saved histories, not reconstructed by eye')
    fig('damage_force_en.png','Reaction force versus applied displacement for the two original archived V0.5 loading histories, re-rendered with English axes from saved numerical arrays.',maxheight=335)
    para('The two curves are research artifacts from a displacement-controlled synthetic damage demonstration. They are not force limits for a healing bone in clinical practice.')

    section('Archived V0.5 history of local damage','18D / Original saved maximum-damage values')
    fig('damage_state_en.png','Maximum local damage variable along the original V0.5 history, replotted using the saved per-step data. This does not constitute a validated fracture-propagation prediction.',maxheight=335)
    para('The damage index is a model state variable, not a measured biological healing score. The current V0.8 FE model is not a revalidation of the earlier V0.5 nonlinear damage theory.')

    section('Explicit error handling, not hidden fallbacks','19 / Domain errors, SDK trust flags, nonfinite values')
    tab([['Failure class','Required handling'],['Invalid input dimensions/order','Reject before entering native library; names/order must match.'],['NaN or infinity in variables','Reject before SDK evaluation.'],['SDK creation or batch error','Query genuine SDK error details; reject untrusted output.'],['Invalid sqrt/division','Return a failure state, never a plausible numeric interval.'],['TINC lower > upper or nominal outside','Reject the graph-point result.'],['Safe additive decomposition','Optionally recompute independent additive blocks natively; interval sum is rounded outward.'],['Non-additive or atomic failure','Do not invent a trusted result; fail closed.']],[194,313])
    para('The official API documents arithmetic and trust error categories including addition (144), subtraction (145), untrusted interval (151), invalid result (153) and standard division/function errors. The approach protects the application against mistaking a failed call for a valid result; it cannot guarantee that the SDK has no undiscovered defects.')

    section('Reproducibility and verified test scope','20 / What ran in this release')
    tab([['Verified artifact','Outcome'],['Archived 221 formula-text hashes','All checked successfully; original files retained.'],['20 new normal-mode paceval graphs','All twenty compared to independent reference arithmetic.'],['20 new TINC-enabled paceval graphs','All twenty independently calculated references enclosed.'],['113,102-character whole expression','Sixteen of sixteen numerical reference points enclosed.'],['Eight additive-block expressions','Sixteen of sixteen reference points enclosed after outward interval addition.'],['Four further archived long FE blocks','Eight of eight independent reference points enclosed for each original SDK graph.'],['NEW 1,728-element FE plus 2 paceval graphs','Full 6x6 compliance; eight of eight original-SDK energy references enclosed for each graph.'],['Fault handling','Negative sqrt, division by zero and nonfinite input rejected.'],['Unit tests','Fourteen of fourteen passed.'],['Full original V0.6 FE pipeline','Not rerun in V0.8; archived provenance maintained.']],[238,269])
    para('The original shared library was supplied privately and is deliberately absent from the source ZIP. Its SDK version and cryptographic digest are included in the machine-readable result files.')

    section('Scientific uncertainty and model limitations','21 / Numerical trust is not clinical confidence')
    tab([['Uncertainty class','Current evidence status'],['Floating-point evaluation','Checked on selected fixed inputs by native SDK/TINC and independent sums.'],['Mesh and discretization','Archived global torsional mesh trend; no demonstrated local stress or fracture convergence.'],['Geometry and CT measurement','Idealized mesh and synthetic HU; no patient segmentation or phantom variability.'],['Constitutive behavior','Unresolved density slope and fitted factors; isotropic elastic approximation.'],['Loading and fixation','No measured fracture-site loading or detailed contact/implant sharing.'],['Biological healing','Historical hypothesis uncalibrated; not active in the actual mechanics.'],['Failure and clinical endpoints','No independently measured individual destructive limits or clinical translation.']],[168,339])
    para('A discrete grid of synthetic perturbations is not a guaranteed worst-case enclosure or a statistical confidence interval. TINC is also not a substitute for interval analysis of the entire FE solve or an uncertainty propagation study.')

    section('Proposed independent specimen-level study','22 / A falsifiable and preregistered validation path')
    para('The primary null hypothesis should be that five additional single-axis stiffness measures do not improve independent prediction over VTR alone. If appropriate paired data become available, the alternative is assessed using fixed model definitions, orientation, input data, sample partitioning and experimental endpoints.')
    tab([['Phase','Independent verification'],['1 / Source acquisition','Approved and rights-cleared CT/DICOM, phantom, fixation geometry, true force and moment axes.'],['2 / Mechanical reproduction','Match FE geometry, boundary conditions, material law, units and actual specimen stiffness.'],['3 / Structural comparison','VTR only vs all axis-specific stiffness vs full compliance-based mixed load response.'],['4 / Failure modeling','Only with paired destructive tests, calibrate strength and fracture energy separately.'],['5 / Held-out results','Split by independent specimen, not by repeated scan; report errors, calibration, uncertainty and negative results.']],[135,372])
    para('Neither a group-mean match nor repeated scans of one sample count as independent observations. A model must be allowed to show no incremental benefit.')

    section('Example institutional cooperation study','23 / AO Research Institute Davos, purely illustrative')
    para('AO Research Institute Davos is mentioned <b>only as an illustrative type of biomechanical research institution</b> for a potential externally organized numerical validation study. No dialogue, institutional approval, partnership, agreement, author involvement, patient-data access or endorsement is claimed. No personal names, academic titles, emails, addresses or individual contact recommendations are given.')
    tab([['Illustrative activity','Research deliverable'],['Reference specification','Common specimen identifiers, CT calibration, geometries, physical boundary conditions and exact source units.'],['Independent reproducibility','Recompute the original FE reference and compare VTR and full multiaxial mechanical quantities.'],['Uncertainty and evidence','Measure model bias, same-specimen pairing, error ranges, mesh/orientation effects and numerical reproducibility.'],['Incremental value test','Predefine no-benefit null and compare VTR-only to a multiaxial method without changing holdouts.'],['Potential progression','Only after bench/ex-vivo validation consider independently approved translational studies.']],[153,354])
    para('This page is a study example, not a proposal addressed to any person or a statement of an existing collaboration.')

    section('Research roadmap and stop conditions','24 / Prioritized technical and scientific work')
    tab([['Priority','Next work','Stop/qualification rule'],['P0','Resolve coefficient/units and reproduce identical FE cases with matched fixture and axes.','No physical parameter claim without unit reconciliation.'],['P0','Seek specimen-paired and rights-cleared real mechanics data.','No clinical benefit claim from synthetic-only experiments.'],['P1','Expose the full six-by-six compliance for mixed load; test orientation and shape sensitivity.','No combined-load energy inferred from diagonal only.'],['P1','Couple a calibrated, mesh-objective nonlinear damage/contact model where experimentally justified.','No failure threshold from hypothetical uncalibrated strengths.'],['P2','Preregister independent comparison against VTR and existing validated FE methods.','Null or negative findings must be reported.']],[64,252,191])
    para('The current V0.8 work establishes an audited arithmetic and model-identifiability foundation. It is not a completed biological healing predictor, an implant-sensor monitoring system or a clinical decision support instrument.')

    section('References and final scientific boundary','25 / Permanent source IDs; no individual names or titles')
    references=[
    ('2022 fracture healing / dual-zone torsion','https://doi.org/10.1038/s41598-022-06267-8'),
    ('2022 callus density/material assignment','https://doi.org/10.1080/10255842.2022.2119383'),
    ('2025 virtual mechanical multiaxial CT modeling','https://doi.org/10.1016/j.jbiomech.2025.112492'),
    ('2026 human-scaled dual-zone study','https://doi.org/10.1115/1.4070473'),
    ('2026 CT voxel/FE sensor study','https://doi.org/10.1016/j.jmbbm.2026.107614'),
    ('2025 sensor-based prognostic simulation','https://doi.org/10.1002/jor.26007'),
    ('2021 experimental strength/stiffness distinction','https://doi.org/10.3389/fbioe.2020.593448'),
    ('paceval SDK documentation','https://github.com/paceval/paceval'),
    ('paceval TINC/API documentation','https://paceval.com/tinc/'),
    ]
    for name,url in references:small(f'<b>{name}:</b> {url}')
    h2('Last word')
    para('The native-SDK computations and their mathematical inclusion checks are real and reproducible with the supplied authorized runtime. The mechanical fracture geometries remain synthetic, the group-average fit is not patient validation, material units remain unresolved and no safe load or true mechanical failure prediction is supported.')
    small('Use `README.md`, `docs/RESEARCH_EXTENSION_V07.md`, `results/*.json` and the test suite for exact traceability. The separate original paceval Developer runtime is intentionally excluded from this public-ready source archive.')

    doc=SimpleDocTemplate(str(DOC),pagesize=A4,leftMargin=MARGIN,rightMargin=MARGIN,topMargin=60,bottomMargin=60,
                          title='Auditable Fracture Load Stability: paceval V0.8.3 Research Whitepaper',
                          author='paceval computational biomechanics research',subject='Synthetic FE / native paceval TINC numerical verification')
    doc.build(story,onFirstPage=make_background,onLaterPages=make_background)
    print(DOC)


if __name__=='__main__':build()
