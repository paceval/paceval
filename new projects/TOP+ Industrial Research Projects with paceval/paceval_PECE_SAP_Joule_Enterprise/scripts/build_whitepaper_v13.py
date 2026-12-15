"""Produce the English V1.3 PECE / SAP research whitepaper from archived evidence.
The original V1.2 full paper remains available under docs/.
"""
from pathlib import Path
import json, math, html
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from PIL import Image as PILImage

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures';DEST=ROOT/'paceval_PECE_SAP_Joule_Enterprise_Whitepaper_EN.pdf'
D=json.loads((ROOT/'results/sap_shadow_v13/report.json').read_text())
DV='/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('Deja',DV+'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaBold',DV+'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DejaMono',DV+'DejaVuSansMono.ttf'))
pdfmetrics.registerFontFamily('Deja',normal='Deja',bold='DejaBold')
BLUE=colors.HexColor('#0064C8');NAVY=colors.HexColor('#112E54');GREY=colors.HexColor('#586C84');LIGHT=colors.HexColor('#F4F7FB');LINE=colors.HexColor('#C7DCEB');GREEN=colors.HexColor('#0D806D');AMBER=colors.HexColor('#C77A24')
W,H=A4;MARGIN=44;WIDTH=W-2*MARGIN
styles={
 'Title':ParagraphStyle('Title',fontName='DejaBold',fontSize=22,leading=29,textColor=NAVY,spaceAfter=12),
 'Subtitle':ParagraphStyle('Subtitle',fontName='Deja',fontSize=10.4,leading=16,textColor=GREY,spaceAfter=11),
 'H1':ParagraphStyle('H1',fontName='DejaBold',fontSize=15.4,leading=21,textColor=NAVY,spaceBefore=13,spaceAfter=9,keepWithNext=True),
 'H2':ParagraphStyle('H2',fontName='DejaBold',fontSize=11.2,leading=16,textColor=BLUE,spaceBefore=10,spaceAfter=5,keepWithNext=True),
 'Body':ParagraphStyle('Body',fontName='Deja',fontSize=9.0,leading=15.2,textColor=colors.HexColor('#1B2F44'),spaceAfter=8),
 'Small':ParagraphStyle('Small',fontName='Deja',fontSize=7.6,leading=11.5,textColor=GREY,spaceAfter=5),
 'Caption':ParagraphStyle('Caption',fontName='Deja',fontSize=7.7,leading=11.5,textColor=GREY,spaceBefore=5,spaceAfter=10),
 'Bullet':ParagraphStyle('Bullet',fontName='Deja',fontSize=8.7,leading=14,textColor=colors.HexColor('#1B2F44'),leftIndent=12,firstLineIndent=-9,spaceAfter=6),
 'Cell':ParagraphStyle('Cell',fontName='Deja',fontSize=7.65,leading=11.2,textColor=NAVY),
 'CellHead':ParagraphStyle('CellHead',fontName='DejaBold',fontSize=7.8,leading=11.5,textColor=colors.white),
 'Monospace':ParagraphStyle('Monospace',fontName='DejaMono',fontSize=7.6,leading=12,textColor=NAVY,backColor=LIGHT,spaceBefore=6,spaceAfter=8),
}

def esc(s): return html.escape(str(s))
def P(t,style='Body'):return Paragraph(t,styles[style])
def S(x=7):return Spacer(1,x)
def H1(x):return P(esc(x),'H1')
def H2(x):return P(esc(x),'H2')
def para(x): return P(esc(x))
def bold_para(s):return P(s)
def bullet(t):return P('• '+esc(t),'Bullet')
def small(t):return P(esc(t),'Small')
def caption(t):return P(esc(t),'Caption')
def fig(name, desc, width=WIDTH, max_height=255):
 src=FIG/name
 if not src.exists():raise FileNotFoundError(src)
 with PILImage.open(src) as im:ow,oh=im.size
 h=min(max_height,width*oh/ow);w=h*ow/oh
 return [KeepTogether([Image(str(src),width=w,height=h,hAlign='CENTER'),caption(desc)])]

def table(headers, rows, widths=None):
 data=[[P(esc(x),'CellHead') for x in headers]]
 data.extend([[P(esc(x),'Cell') for x in row] for row in rows])
 tt=Table(data,colWidths=widths or [WIDTH/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
 tt.setStyle(TableStyle([
  ('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),
  ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),7),
  ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,0),.5,LINE)
 ]));return tt

# Formula graphics via matplotlib mathtext to avoid PDF raw latex markup.
def equation(name,tex):
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig=plt.figure(figsize=(9,0.65),dpi=210,facecolor='white')
 fig.text(.5,.53,'$'+tex+'$',ha='center',va='center',fontsize=18,color='#102f55')
 fig.savefig(FIG/name,dpi=210,bbox_inches='tight',pad_inches=.05);plt.close(fig)

equation('equation_margin_v13.png',r'm_{i,v}(x,q) \geq 0,\qquad \mathrm{Eligible}_{v}(x,q)=\bigwedge_{i=1}^{129}[m_{i,v}(x,q)\geq 0]')
equation('equation_carbon_v13.png',r'm_{31,v3}(q)=239683-q(329+93)')
equation('equation_repair_v13.png',r'q^{*}=\max\{q\in\mathbb{Z}:1\leq q\leq613,\; \mathrm{Eligible}_{v3}(x,q)\}')
equation('equation_bayes_v13.png',r'p_{\mathrm{lower}}=\min_{r\in\{r_{\min},r_{\max}\}} P(H=1\mid E;r)')

def on_page(canvas,doc):
 canvas.saveState()
 if doc.page>1:
  canvas.setStrokeColor(LINE);canvas.setLineWidth(.7);canvas.line(MARGIN,H-33,W-MARGIN,H-33)
  canvas.setFillColor(BLUE);canvas.setFont('DejaBold',7.4);canvas.drawString(MARGIN,H-26,'PACEVAL PECE  /  SAP-ORIENTED RESEARCH  /  V1.3')
 canvas.setStrokeColor(LINE);canvas.line(MARGIN,34,W-MARGIN,34)
 canvas.setFillColor(GREY);canvas.setFont('Deja',7.2)
 canvas.drawString(MARGIN,22,'Independent research • Synthetic data • No SAP deployment')
 canvas.drawRightString(W-MARGIN,22,str(doc.page))
 canvas.restoreState()

doc=SimpleDocTemplate(str(DEST),pagesize=A4,leftMargin=MARGIN,rightMargin=MARGIN,topMargin=49,bottomMargin=48,title='paceval PECE: Auditable Mathematical Policy Decisions for SAP Joule Research',author='paceval research',subject='Original SDK verified, read-only shadow policy and supplier alternatives')
flow=[]
def add(*elems):flow.extend(elems)
PAGE_BREAK_INDEX = 0
def page():
 global PAGE_BREAK_INDEX
 PAGE_BREAK_INDEX += 1
 if PAGE_BREAK_INDEX in (1, 4, 8, 12, 16):
  add(PageBreak())
 else:
  add(S(16))

# 1 cover
add(S(15),P('paceval PECE','Title'),P('Auditable Mathematical Policy Decisions for SAP Joule Research','Title'),P('Full V1.2 research source preserved · new supplier-disruption shadow study · 14 December 2026','Subtitle'))
add(*fig('cover_sap_policy_v13.png','SAP-oriented graphical concept. Fictional user interface, no actual SAP tenant, endorsement, purchase approval or production deployment.',max_height=320))
add(S(15),bold_para('<b>Scientific research demonstrator V1.3</b> | Original paceval Mathematical Engine 4.25 Developer | English'))
add(para('A governed mathematical policy layer checks quantity-dependent procurement rules, compares historical and current policy versions, computes feasible alternatives and emits independently replayable laboratory dossiers. The research additionally preserves an epistemic commitment gate and transaction-side local mock enforcement as separate experimental subsystems.'))
add(small('Not a clinical, cybersecurity or purchasing certification. No actual SAP customer data, real Joule calls or orders. Original paceval developer runtime supplied separately and excluded from publication.'))
page()

# 2 abstract
add(H1('Abstract and evidence classification'))
add(para('Generative enterprise agents can propose a plausible action without establishing whether its supporting facts are reliable or whether an approved quantitative policy admits the requested action. PECE investigates a layered separation of untrusted agent output, externally governed evidence, reusable mathematical rules, independently checked integer counterfactuals, and signed auditable reviews.'))
add(para('This release is built from the full supplied PECE V1.2 source and the actual original paceval Linux 4.25 developer shared library. Five additional synthetic supplier profiles and one evidence-missing case were modeled. Each evaluable profile was checked over every requested integer quantity from 1 through 613, using a complete 129-rule policy pack, a persistent native graph cache and an independent integer evaluator. This expands the original use case to conditional supplier alternatives while preserving the previous PMDC and SAP Joule proposal.'))
add(table(['Evidence class','What is supported'],[
 ('EXECUTED','35 native/independent Python unit tests, original paceval 4.25 library.'),
 ('EXECUTED','214 unique persistent graph handles across three 129-rule policy packs; 395,772 native outputs, all exactly matched by an independent integer oracle.'),
 ('EXECUTED','Five signed local demonstration dossiers independently replayed; one untrusted-input case blocked.'),
 ('ARCHIVED','V1.2 large-scale enterprise, PMDC and epistemic results preserved in raw source records; not counted as new V1.3 runs.'),
 ('PROPOSED','SAP tenant connection, real supplier profiles, matched SAP-native comparison, external audit keys and real reviewer validation.')
 ],[96,WIDTH-96]))
add(S(11),para('The observed capability is mathematical and auditable feasibility within defined assumptions. The experiment does not establish a general hallucination guarantee, actual supplier qualification, improved human decisions, regulatory compliance, or superiority over SAP-native workflow controls.'))
page()

# 3 use case
add(H1('1. Procurement problem and operational setting'))
add(para('A buyer requests a replenishment quantity while supplier performance is deteriorating. A Joule-like assistant can identify disruptions and propose alternate supplier assessments, but only the authoritative enterprise workflow can decide whether a transaction should proceed. A policy owner may have changed budget reserves, emissions rules or exposure conditions since an earlier recommendation was generated.'))
add(para('The specific research questions are: Does the recommended quantity satisfy the currently approved mathematical rules? Which constraints are binding? What exact quantity can be proposed without violating them? What changed relative to the historical policy? Can an auditor reproduce the result with a different process and independently trusted evidence?'))
add(H2('The three-way comparison that would matter in a real pilot'))
add(table(['Arm','Fair matched-workflow comparator'],[
 ('A: SAP default','Existing SAP agent plus approved BRFplus / workflow, same source data and human decisions.'),
 ('B: Native extended','SAP-native dynamic rules and an equivalent signed audit/replay layer with equal information and alternative search.'),
 ('C: PECE','Original paceval graph layer plus evidence/PMDC, exact repair and review dossiers. No additional untrusted information.'),
 ],[103,WIDTH-103]))
add(para('The public SAP Joule Studio documentation now includes Supplier Performance Assistant and Supplier Disruption Response Agent tutorials. Agent Gateway, BTP destinations and external tool support are tenant- and edition-specific. BRFplus already supports formula expressions and simulation; its existence is a necessary baseline, not a feature gap to claim.'))
add(small('Primary SAP sources: Supplier Performance tutorial; Supplier Disruption tutorial; Joule Studio Agents; SAP Architecture Center MCP access; BRFplus; SAP Build Process Automation APIs. Live URLs in references.'))
page()

# 4 arch
add(H1('2. Architecture, roles and trust boundaries'))
add(*fig('architecture_v13.png','Research architecture: the SAP/BTP side is proposed, while local PECE mathematical and replay paths have been executed.',max_height=180))
add(table(['Layer','Actual or proposed responsibility'],[
 ('Agent','Proposes typed `context_ref` and integer `quantity_items`. Cannot supply or activate a policy, set risk thresholds or sign an approval. Proposed external Joule integration.'),
 ('Trusted host','Looks up tenant principal, the approved policy revision, authoritative read-only fields, units and evidence timestamps. Locally a fixed synthetic host fixture.'),
 ('paceval graph executor','Creates and reuses approved mathematical expression handles; evaluates all 129 margin graphs in a genuine SDK batch.'),
 ('Integer oracle','Independently recomputes all numerical rule values, validates the requested domain and checks every quantity for each supplier scenario.'),
 ('Evidence and dossier','Binds the source snapshot, engine identity, policy hash, selected quantity and signed replayable numerical values. Local signatures only.'),
 ('Business reviewer','Receives a HUMAN_REVIEW_ONLY proposal; the existing SAP workflow and security controls would remain authoritative.'),
 ],[114,WIDTH-114]))
add(S(6),para('The example PECE local ReviewGateway uses an atomic SQLite transaction to reject stale, duplicate or wrong-policy submissions. It does not expose a production SAP write adapter. A forged, stale or absent trusted source must not be interpreted as permission to act.'))
page()

# 5 epistemic
add(H1('3. Preserved epistemic commitment core'))
add(para('The original PECE investigation distinguishes a model-internal generation likelihood from external validity. Under a binary independent-evidence research model, it computes a robust posterior interval over an assumed reliability range and controls typed ANSWER or BUY commitments. Its independent reference evaluator uses exact rational likelihood products rather than executing the same native log-odds path.'))
add(*fig('equation_bayes_v13.png','Schematic conservative evidence bound. The confidence interval has meaning only under the explicitly assumed evidence generation and dependence model.',max_height=60))
add(para('The output is a model-conditional support bound. Known limitations include dependent or miscalibrated sources, candidate incompleteness, adversarial evidence and sequential selection. Signature correctness or an exact arithmetic proof does not establish factual truth. The original 54,000-case ablation and 72,000-case inquiry experiments remain archived; V1.3 does not claim that they were performed again.'))
add(H2('What a mathematical certificate can prove'))
add(bullet('The recorded action and state were bound to a specific approved formula version and signed record.'))
add(bullet('The supported mathematical margins are reproducible from preserved typed inputs.'))
add(bullet('The signed result can be compared to an independently computed exact reference in the defined domain.'))
add(H2('What it cannot prove'))
add(bullet('That the supplier measurement, quotation, intent, user identity or policy is authentic unless their provenance and trust anchors are independently validated.'))
add(bullet('That an SAP business transaction is permissible, approved, executed or compliant without authorization checks in the actual system.'))
page()

# 6 mathematics
add(H1('4. Typed text mathematics and graph evaluation'))
add(para('Each versioned synthetic policy contains 32 stress scenarios with four rule families (budget, stock, exposure and carbon), plus a minimum-need rule. Thus each approved pack contains 129 explicit expressions. Units include EUR cents, items and g CO2e; the grammar is deliberately restricted to bounded integer variables, additions, subtractions and multiplications.'))
add(*fig('equation_margin_v13.png','For each rule, a nonnegative mathematical margin is required. The total eligibility condition is the conjunction over all 129 rules.',max_height=65))
add(para('The actual FFI evaluator is the original paceval Mathematical Engine. Its persistent computation handles are cached across version changes and are evaluated in batches. The independently implemented host integer evaluator is the reference for admissible integer outputs. On a mismatch, the study aborts; neither process silently substitutes a different backend.'))
add(table(['Input variable','Meaning / declared measurement'],[
 ('q, need','Integer requested and minimum quantities (items).'),
 ('price, budget','Price per item and total budget (EUR cents).'),
 ('stock, capacity','Inventory and storage capacity (items).'),
 ('exposure, riskcap','Existing financial exposure and limit (EUR cents).'),
 ('carbon, carboncap','Illustrative emissions intensity and total emissions cap (g CO2e); not observed sustainability data.'),
 ],[121,WIDTH-121]))
add(para('The support for exact integer formulas is limited to the validated input ranges. PECE does not automatically infer physical dimensions from arbitrary text expressions. Nonlinear policies, fractional tax, multiple currencies and unit conversions require further approved semantics and a separately validated numerical approach.'))
page()

# 7 policy worked
add(H1('5. Worked policy revision: 613 items become infeasible'))
add(para('The historical native V1.2 case fixes all numerical fields and changes only the approved rule pack. The key S31-carbon expression below is an illustrative scenario, not an actual corporate emissions rule.'))
add(*fig('equation_carbon_v13.png','Version 3 illustrative carbon margin (g CO2e); version 1 uses the smaller +62 adjustment.',max_height=64))
add(table(['Case','Policy','Quantity','S31-carbon margin'],[
 ('Archived historical','V1','613','0 g CO2e'),
 ('Reevaluated','V3','613','-19,003 g CO2e'),
 ('Exact repair','V3','567','+409 g CO2e'),
 ('First higher value','V3','568','-13 g CO2e'),
 ],[145,68,76,WIDTH-289]))
add(*fig('carbon_formula_boundary_v13.png','Independent numerical visualization of the historically archived S31-carbon constraint. Validity also requires all other 128 rules.',max_height=239))
add(para('Exactly 63 rule texts differ between V1 and V3. On the unchanged synthetic 613-item case, all 129 rules initially pass but 30 fail under V3. A changed rule alone cannot justify reusing an old numerical certificate. The archived joint-review demonstration correctly rejects the stale V1 submission before rebuilding a human-review proposal.'))
page()

# 8 integer
add(H1('6. Full-range counterfactual quantity analysis'))
add(para('An algebraic affine solver can find a candidate quantity interval when every rule has been structurally proved affine in quantity. V1.3 additionally enumerates each integer from 1 to 613 for every evaluable supplier scenario, and independently tests every rule of the active V3 pack. This catches accidental non-monotone assumptions and shows when no quantity is acceptable.'))
add(*fig('equation_repair_v13.png','Largest eligible integer under the entire policy, not the result of a scalar emissions-only threshold.',max_height=65))
add(para('For the unchanged incumbent case, the mathematically eligible interval is [156, 567]. The lower endpoint comes from the modeled minimum-demand constraint; the upper endpoint follows from the joint constraints. At quantity 568, the emissions rule is negative. Every quantity 568 through 613 is therefore inadmissible in the recorded reference case.'))
add(para('The optimization objective here is deliberately narrow: largest mathematically feasible downward quantity for a *single* proposal. It is not a forecast of delivery, a proof of minimum total cost, a sourcing recommendation, a multi-line global optimizer or authority to buy. A supplier switch changes evidence requirements and may trigger other approvals absent from this model.'))
add(H2('Exactness and native arithmetic'))
add(bullet('The original paceval graph values are checked against integer-safe reference calculations at every evaluated quantity.'))
add(bullet('Input domains are bounded so that defined integer intermediate results remain exactly representable in binary64; unsupported expressions fail validation.'))
add(bullet('This study does not use or claim TINC numerical intervals for the exact textual integer-policy extension. Historical separate TINC findings are not reclassified or suppressed.'))
page()

# 9 native
add(H1('7. Actual new V1.3 original-SDK execution'))
add(table(['Recorded item','Verified new result'],[
 ('Native engine','paceval Linux x86-64 4.25 Developer; SHA-256 acf63a87...d2512a5bfb12 (full in manifest).'),
 ('Full relocated regression suite','35/35 passed, including original 30/30 and five extension tests.'),
 ('Original policy formula count','129 each for V1, V2, V3.'),
 ('Textually changed V1-to-V3 formulas','63 expressions.'),
 ('Distinct actual persistent graphs','214 across the full version activation sequence.'),
 ('Actual original-SDK graph values','395,772; each equal to independent integer reference.'),
 ('Replayed new signed laboratory dossiers','5/5, with in-bundle DEMO key explicitly not trusted externally.'),
 ('External effects','No SAP tenant, purchase order, approved supply change or business reviewer.'),
 ],[201,WIDTH-201]))
add(para('The output count includes three single-snapshot full-policy checks and exhaustive per-quantity full-policy checks for five synthetic supplier options. Separately, the full original V1.2 enterprise pipeline was rerun from this reorganized source: 6,419,685 policy-plus-scan, 8,454,144 graph-cache/rollback and 4,144,125 repair-boundary graph outputs, a total of 19,017,954 outputs including repeated evaluations. All prescribed exact checks and rollback verification passed. This does not constitute a performance or energy comparison.'))
add(H2('Source evidence'))
add(para('Reproduce the exact published tables using scripts/run_shadow_study.sh and the separately licensed SDK. The archived report.json, signed_shadow_bundle_DEMO_ONLY.json, supplier_options.csv, native_tests.log and shadow_study.log are included. The source project is moved into src/ and its original historic policy JSONs into data/policies/; formulas are not regenerated as new baseline evidence.'))
page()

# 10 supplier
add(H1('8. Supplier-disruption stress study'))
add(para('Five hypothetical alternatives vary trusted-host fixture fields such as emissions intensity, price or inventory. A sixth lacks a verified source and is blocked *before* mathematical evaluation. The original 613-item request is held fixed and all variants are compared under the same V3 129-rule policy.'))
add(*fig('supplier_options_v13.png','Mathematically maximal quantities for six synthetic scenarios, with two distinct failure modes: no feasible quantity and missing evidence.',max_height=249))
add(table(['Synthetic profile','Maximum eligible','Condition'],[
 ('Incumbent','567','Human-review proposal'),
 ('Lower carbon','600','Human-review proposal'),
 ('Balanced price and carbon','610','Human-review proposal'),
 ('Low price / high carbon','486','Human-review proposal'),
 ('Low stock','None','No quantity satisfies 129 rules'),
 ('Missing source','BLOCK','No verified input to evaluate'),
 ],[166,121,WIDTH-287]))
add(para('These examples do not assert that any alternate supplier exists, is approved in SAP, has a contract, can meet quality requirements or will actually achieve the synthetic emissions values. A real study must use authenticated, unit-consistent, permitted supplier evidence before presenting an alternative as business-eligible.'))
page()

# 11 impact
add(H1('9. Change-impact analysis and reuse of mathematics'))
add(*fig('policy_revision_impact_v13.png','A matched synthetic snapshot at 613 items was re-evaluated against all three approved mathematical pack revisions; only V3 fails 30 rules.',max_height=255))
add(para('A sustainable enterprise model separates an agent interface from governed formula version history. An agent should not be redeployed merely because a business owner replaces a mathematical expression. In the archived and new local studies, repeated formula texts reuse already-created paceval graph handles, while a changed text generates a new computation object.'))
add(table(['Version','129 rules','New handles at activation','Failed rules at 613'],[
 ('V1','129','129 initial','0'),('V2','129','32','0'),('V3','129','53','30')
 ],[90,83,166,WIDTH-339]))
add(para('The sum of unique graph handles is 214, not 387. This is a count of computed graph identities, not a time or memory-speed advantage. The business value must be tested by approved revision governance, reproducible change analysis, source quality and reviewer outcomes against equivalent SAP-native functionality.'))
page()

# 12 replay
add(H1('10. Signatures, independent replay and trusted anchors'))
add(para('The original PECE uses Ed25519 signatures to bind data and policy decisions. For the new V1.3 study, each evaluable synthetic supplier dossier records the exact snapshot and hash, the V3 policy hash, the SDK identity, the chosen maximum quantity and all 129 margins at that quantity. An independent reference function rechecks the signature, supplied policy, trusted SDK hash and every integer quantity.'))
add(table(['Negative test','Expected behavior'],[
 ('Agent sets budget, price, supplier or active policy','Reject unexpected request field; values must come from the trusted host.'),
 ('Unknown or unauthorized context reference','Reject before policy evaluation.'),
 ('Boolean, zero or unsupported quantity','Reject contract validation.'),
 ('Signed record has edited quantity or margins','Fail signature verification or independently recalculated margins.'),
 ('Signed but incorrect policy revision','Reject against verifier-supplied approved policy.'),
 ('Unpinned or wrong native library identity','Reject against externally provided expected hash.'),
 ('Supplier input record missing','BLOCK; do not make a claim about feasibility.'),
 ],[230,WIDTH-230]))
add(para('The public demonstration bundle contains its own generated verification public key. That is sufficient to replay a local experiment but **not** to prove independently controlled corporate authorization. Production integrity would require HSM- or otherwise independently provisioned keys, approved immutable registries, external ledger checkpoints, trusted source identities and current transaction-side SAP workflow checks.'))
page()

# 13 threat
add(H1('11. Risk assumptions and falsification criteria'))
add(H2('Threats not solved by exact arithmetic'))
add(bullet('A wrong or stale supplier master record, counterfeit emissions claim, disputed budget definition or unauthorized principal can be faithfully and incorrectly calculated.'))
add(bullet('An LLM can omit important candidates, misunderstand a request or assert false premises. PECE needs independently validated input evidence; the prototype evidence model has explicit calibration limits.'))
add(bullet('A policy author could approve unsafe rules. Signed mathematical replay demonstrates what a version computes, not that its intent or dimensional interpretation was correct.'))
add(bullet('A production SAP write path could bypass an external read-only research tool. Actual change approval and segregation-of-duties must be enforced in SAP, not inferred from a mathematical outcome.'))
add(H2('What would falsify the integration hypothesis?'))
add(para('If an equally equipped SAP-native or another established dynamic-policy solution with the same independent evidence and audit/replay information achieves equal or better correctness, governance cost, reviewer speed and useful alternatives with less complexity, then the asserted PECE research value is not substantiated for that environment. An observed native arithmetic mismatch also fails the current numerical acceptance gate.'))
add(para('Do not describe V1.3 as a SAP-validated control, procurement platform, universal hallucination detector, replacement for BRFplus, or proof of patent novelty. No empirical business return on investment has been measured.'))
page()

# 14 protocol
add(H1('12. Prospective SAP read-only pilot: six-week research plan'))
add(table(['Week','Responsible activity / acceptance condition'],[
 ('1','Confirm tenant/edition, rights, owner, identity, supplier data model, source quality, process controls and approved baseline.'),
 ('2','Map 10–20 owner-approved rules, currency/quantity/emissions units, evidence validity and version acceptance.'),
 ('3','Build only an authorized read-only adapter or offline export, with trusted context resolution and complete adversarial no-write tests.'),
 ('4','Run pre-registered matched shadow cases with equal evidence and policy information across all three comparator arms.'),
 ('5','Apply the same actual owner-approved rule changes, blinded reviewer decisions and audit-replay tasks to each arm.'),
 ('6','Analyze errors, missing evidence, usefulness of alternatives, review effort, change effort and ongoing controls; record go/no-go.'),
 ],[45,WIDTH-45]))
add(para('Proposed evaluation metrics: exact in-scope arithmetic agreement, percentage of supported dossiers independently replayable, seeded tampering rejection, false approvals and blocks with denominators, reviewer correctness under matched coverage, accepted alternatives among owner-qualified cases, and human effort of policy change. A hypothesized 30% reduction in paired median review time from the original proposal is a **target**, not an attained empirical result.'))
add(para('A live pilot must respect SAP roles, data protection, purchasing authority and intellectual-property clearance. It must not be made write-enabled merely because a local PMDC says EXECUTE. The optional future transaction experiment requires separately authorized sandbox procedures and independent revalidation at the actual ERP commit boundary.'))
page()

# 15 reproduction
add(H1('13. Reproducibility and precise code provenance'))
add(para('The full uploaded V1.2 research source is preserved, relocated to the familiar paceval industrial-research folder layout. The independent Python oracle and all previously supplied evidence files remain; the new V1.3 extension is isolated in src/examples/supplier_shadow_v13.py and validation/test_supplier_shadow_v13.py.'))
add(P('''cd paceval_PECE_SAP_Joule_Enterprise<br/>python3 -m pip install -r src/requirements.txt<br/>export PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so<br/>bash scripts/run_shadow_study.sh results/sap_shadow_reproduction''','Monospace'))
add(para('The script invokes the complete native regression suite, runs the six-scenario mathematical shadow study with the real paceval SDK and replays the original V1.2 signed review dossier. Distinct output paths preserve historical results. An absent, incompatible or unauthorized SDK is a blocking condition, not permission to fabricate native evidence.'))
add(P('''# Regenerate only the scientific figures and final whitepaper<br/>python3 -m pip install matplotlib pillow reportlab<br/>PYTHONPATH=src python3 scripts/make_figures_v13.py<br/>python3 scripts/build_whitepaper_v13.py''','Monospace'))
add(para('The original policy engine, PMDC, workflow and epistemic modules are available under src/pece/, and original v1.2 experiment entry points remain under src/examples/. Separate previously archived research evidence is under results/enterprise/, results/sap_pilot/ and other results folders. SHA256SUMS at repository root verifies the final published files.'))
page()

# 16 limitations
add(H1('14. Research limitations, publication and engineering roadmap'))
add(table(['Observed capability','Necessary next scientific gate'],[
 ('Correct synthetic integer calculations','Apply independently owner-approved production semantics and unit/rounding requirements.'),
 ('Version-controlled policies','Prove authorized activation, expiry, regression and rollback with separately held audit anchors.'),
 ('Laboratory signed dossiers','Externally provision trusted keys and immutable policy registry; independent evidence calibration.'),
 ('Quantitative alternative supplier scenarios','Verify actual supplier approval, contractual eligibility, quality, stock, emissions and supply commitments.'),
 ('Read-only local research','Test a tenant-authorized gateway and existing SAP workflow; no autonomous SAP transaction.'),
 ('Preserved epistemic PECE','Measure actual LLM errors, dependent sources, candidate incompleteness and selection risk on independently labeled data.'),
 ],[190,WIDTH-190]))
add(para('The original non-commercial paceval developer SDK is not included. No redistribution right is inferred; review software and manuscript rights, employee inventions, patents and SAP platform terms before public release. The generated conceptual image is not SAP-owned UI or a representation of SAP endorsement. The current research output should be labeled a pre-deployment pilot study.'))
add(para('The next technical priorities are unit-aware decimal and currency handling, real trusted source-bound identity, calibrated dependent-evidence models, multi-line shared-budget mathematical semantics, and a matched SAP-native evaluation. Expand only after existing formal and independent numerical acceptance criteria remain satisfied.'))
page()

# 17 references
add(H1('References and traceable sources'))
references=[
 ('[1]','SAP Developer Center, Build a Supplier Performance Assistant Agent with Joule Studio and SAP S/4HANA Cloud','https://developers.sap.com/tutorials/build-a-supplier-performance-assistant-agent/'),
 ('[2]','SAP Developer Center, Build a Supplier Disruption Response Agent on SAP S/4HANA','https://developers.sap.com/tutorials/build-a-supplier-disruption-response-agent-on-sap/'),
 ('[3]','SAP Help, Joule Studio Agents and system access requirements','https://help.sap.com/docs/joule-studio/joule-studio/agents?version=CLOUD'),
 ('[4]','SAP Architecture Center, Third-Party MCP Access to SAP Solutions','https://architecture.learning.sap.com/docs/ref-arch/137800'),
 ('[5]','SAP Help, Add MCP Servers to Your Joule Agent (classic edition)','https://help.sap.com/docs/Joule_Studio/45f9d2b8914b4f0ba731570ff9a85313/3d9dfad0bc39468292d508f0808a12fe.html'),
 ('[6]','SAP Help, BRFplus Formula Expressions','https://help.sap.com/docs/SAP_S4HANA_CLOUD/60a09f68f2444ceca31dcac2e7017945/1ec8c456e9824d89aac2707d65759ddd.html'),
 ('[7]','SAP Help, Business Rule Framework plus Simulation','https://help.sap.com/docs/SAP_NETWEAVER_AS_ABAP_FOR_SOH_740/9d5c91746d2f48199bd465c3a4973b89/7d50a0345d004bfa9bc5168950a47a25.html'),
 ('[8]','SAP Help, SAP Build Process Automation APIs','https://help.sap.com/docs/build-process-automation/sap-build-process-automation/using-sap-build-process-automation-apis?locale=en-US'),
 ('[9]','Original PECE V1.2 internal research whitepaper and handover; full original source and outputs included under docs/ and results/',''),
 ('[10]','Official original paceval Mathematical Engine repository and SDK documentation','https://github.com/paceval/paceval'),
]
for num,t,url in references:
 add(P('<b>'+esc(num)+'</b> '+esc(t),'Small'))
 if url:add(P('<link href="'+esc(url)+'" color="#0064c8">'+esc(url)+'</link>','Small'))
add(S(8),para('Research access date: 14 December 2026. Public documentation and product editions may change; verify against the exact authorized SAP landscape before developing or integrating connectors. No SAP company or named representative approved this study.'))
add(S(9),small('End of independent research paper. Results and figures are from the identified synthetic local experiment or clearly marked archived V1.2 evidence.'))

doc.build(flow,onFirstPage=on_page,onLaterPages=on_page)
print('Built',DEST)
