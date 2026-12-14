#!/usr/bin/env python3
"""Create the English CryptoShield v0.4 paper from actual native-SDK results.
Figures live at ../figures, and source data in ../results. ReportLab only.
"""
from pathlib import Path
import json, csv, re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT,TA_CENTER
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures'; OUT=ROOT/'paceval_CryptoShield_Runtime_Assurance_Whitepaper_EN.pdf'
F1='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';F2='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';FM='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
for name,filename in [('DVS',F1),('DVS-Bold',F2),('DVS-Mono',FM)]:
    pdfmetrics.registerFont(TTFont(name,filename))
pdfmetrics.registerFontFamily('DVS',normal='DVS',bold='DVS-Bold')
NAVY=HexColor('#132D42');TEAL=HexColor('#008C86');GREY=HexColor('#566A76');LIGHT=HexColor('#F0F5F7');GOLD=HexColor('#AC7429');RED=HexColor('#B34E49')
styles={
 'kicker':ParagraphStyle('kick',fontName='DVS-Bold',fontSize=9,leading=13,textColor=TEAL,spaceAfter=7),
 'title':ParagraphStyle('title',fontName='DVS-Bold',fontSize=25,leading=32,textColor=NAVY,spaceAfter=13),
 'h1':ParagraphStyle('H1',fontName='DVS-Bold',fontSize=17,leading=22,textColor=NAVY,spaceBefore=16,spaceAfter=10,keepWithNext=True),
 'h2':ParagraphStyle('H2',fontName='DVS-Bold',fontSize=11.2,leading=15,textColor=TEAL,spaceBefore=11,spaceAfter=6,keepWithNext=True),
 'body':ParagraphStyle('Body',fontName='DVS',fontSize=9.35,leading=15.3,textColor=NAVY,spaceAfter=8),
 'small':ParagraphStyle('Small',fontName='DVS',fontSize=7.65,leading=11,textColor=GREY,spaceAfter=6),
 'caption':ParagraphStyle('cap',fontName='DVS',fontSize=8,leading=11,textColor=GREY,spaceBefore=3,spaceAfter=11),
 'table':ParagraphStyle('Tbl',fontName='DVS',fontSize=8,leading=12,textColor=NAVY),
 'tblhead':ParagraphStyle('TblHead',fontName='DVS-Bold',fontSize=7.7,leading=11,textColor=colors.white),
 'mono':ParagraphStyle('Mono',fontName='DVS-Mono',fontSize=7.3,leading=12,textColor=NAVY,spaceAfter=8),
 'center':ParagraphStyle('Center',fontName='DVS-Bold',fontSize=11,leading=15,textColor=NAVY,alignment=TA_CENTER),
}
PAGE_W,PAGE_H=A4; LEFT=43;RIGHT=43;WIDTH=PAGE_W-LEFT-RIGHT
story=[]
def p(txt,typ='body'): story.append(Paragraph(txt,styles[typ]))
def h(txt):p(txt,'h1')
def h2(txt):p(txt,'h2')
def page():story.append(PageBreak())
def cap(txt):p(txt,'caption')
def fig(name,description,width=WIDTH,limit=300):
    from PIL import Image as PIL
    path=FIG/name
    with PIL.open(path) as im:fw,fh=im.size
    scale=min(width/fw,limit/fh)
    story.append(Image(str(path),width=fw*scale,height=fh*scale))
    cap(description)
def table(cols,rows,widths=None):
    data=[[Paragraph(str(v),styles['tblhead']) for v in cols]]+[[Paragraph(str(v),styles['table']) for v in r] for r in rows]
    t=Table(data,colWidths=widths or [WIDTH/len(cols)]*len(cols),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
       ('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),NAVY),
       ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),
       ('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),
       ('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),
       ('LINEBELOW',(0,0),(-1,0),.5,TEAL),('LINEBELOW',(0,1),(-1,-1),.2,HexColor('#E2E9EC')),
    ]))
    story.append(t);story.append(Spacer(1,11))
def bullet(txt): p('•  '+txt)

def decorate(canvas,doc):
    canvas.saveState()
    canvas.setFillColor(NAVY);canvas.rect(0,PAGE_H-30,PAGE_W,30,fill=1,stroke=0)
    canvas.setFont('DVS-Bold',7);canvas.setFillColor(colors.white)
    canvas.drawString(LEFT,PAGE_H-19,'PACEVAL  /  CRYPTOSHIELD  /  RESEARCH V0.4')
    canvas.setStrokeColor(TEAL);canvas.line(LEFT,37,PAGE_W-RIGHT,37)
    canvas.setFont('DVS',7);canvas.setFillColor(GREY)
    canvas.drawString(LEFT,24,'Research only · abstract policy · no Bitcoin funds or production signer')
    canvas.drawRightString(PAGE_W-RIGHT,24,str(doc.page))
    canvas.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=LEFT,rightMargin=RIGHT,topMargin=49,bottomMargin=48,
                       title='paceval CryptoShield: Independent Mathematical Security Watchdog, Research V0.4',author='paceval research project',subject='Reproducible mathematical runtime assurance, Bitcoin custody threat model')
# Cover
p('PACEVAL / APPLIED SECURITY RESEARCH / DECEMBER 2026','kicker')
p('CryptoShield: Independent Mathematical Security Watchdog','title')
p('Versioned authorization-path analysis, correlated cryptographic risk, exact verification and recovery planning for custody research.','body')
fig('00_cryptoshield_hero.png','Original conceptual title illustration. A policy decision engine and several possible authorization routes are shown as an artistic representation, not an actual deployed security component.',width=410,limit=345)
p('v0.4  |  14 December 2026  |  Original paceval 4.25 SDK actually executed  |  Synthetic, non-clinical, non-production security research','small')
p('<b>Important:</b> the demonstrated `HOLD` is a mathematical laboratory decision. It does not prevent Bitcoin consensus-valid spends without a protected required signer or appropriate enforced script condition. No real funds or private keys were used.','small')
page()

h('Executive abstract and scope')
p('Cryptographic resilience requires analyzing every possible authorization and recovery path rather than merely replacing a signature scheme. A local policy engine cannot veto an independently consensus-valid Bitcoin transaction. This study evaluates whether explicit, versioned mathematical models based on real reusable paceval graphs can expose an abstract bypass and support fail-closed decisions while preserving a separate exact reference oracle.')
p('The user-supplied original v0.2 implementation was rerun with the original paceval 4.25 Linux library. This version extends it with a new experimental policy compiler and seven persistent TINC-enabled expressions, two controlled authorization policies, independently enumerated minimal cut sets, a bounded exact-rational certification audit over 3,015 native inputs, and a laboratory-only authenticated evidence authority with persisted nonce state.')
table(['Evidence level','What this release supports'],[
    ('EXECUTED original v0.2','25,440 authentic graph values; 4,608 synthetic state records; 60 small portfolio optimization instances and separate HMAC/signature tests.'),
    ('EXECUTED v0.4–v0.4','2 × 4,614 state and negative-flag inputs; 7 graphs per policy; 3,015 rational inputs; ten numeric refusal/boundary tests; 16 lab-authority unit tests.'),
    ('VERIFIED independent','Exact integer and Boolean reference for both scenarios, Fraction-based interval checks, closed-form minimal-set enumeration.'),
    ('BLOCKED / NOT DONE','Bitcoin Core regtest transaction execution, real signer enforcement, verified descriptor mapping, physical watchdog, any post-quantum consensus deployment.'),
],[120,WIDTH-120])
p('The principal result is an explicit distinction: the historical baseline has a recovery route not requiring W and is rejected by a stricter static gate; the mandatory-W model allows controlled decisions in its synthetic state space but creates an availability dependency and does not establish a real-world enforcement channel.')

h('1. Problem and threat assumptions')
p('A custody authorization may combine a normal path, an emergency recovery path and time-dependent alternative routes. A signature compromise, loss of a credential or unreliable evidence source can affect these paths differently. The model uses four credentials C, H, L, W, and a shared-cause indicator S. A compromised cryptographic primitive is distinct from an owner credential that is unavailable. The shared cause S independently compromises C and L in the algebraic abstraction.')
fig('01_architecture.png','High-level experimental architecture. The proposed protected signer or consensus-enforced alternative shown as a future boundary is not implemented.',limit=220)
p('The trust boundary is strong: the declared path list must cover every actually spendable branch, the evidence issuer must not lie, the owner intent must be verifiable, the policy and signer must be protected, and the graph results must agree with the exact reference. Failure of any assumption must be treated conservatively.')

h('2. Reproducible policy variants')
p('The grammar is deliberately closed: `normal | recovery`, activation tick 0-2, and a nonempty conjunction of letters from CHLW. Lines are ORed. A path is considered available only if unlocked and all owner credentials in it are available. A path is unsafe if it can be satisfied by the model attacker with all relevant credentials compromised; this includes the C/L common cause.')
table(['Policy','Normal','Recovery','Result within v0.4'],[
    ('Original baseline','CHW at tick 0','HL at tick 2','Rejected: W is missing from one declared path.'),
    ('Mandatory-W research version','CHW at tick 0','HLW at tick 2','Static W requirement holds; other guards may approve or request recovery.'),
],[117,115,126,WIDTH-358])
fig('02_policy_comparison.png','Original paceval graph output and independent oracle classification across 4,614 synthetic records per policy. These counts are not calibrated security probabilities.',limit=260)
p('The baseline is intentionally rejected <b>by the new v0.4 gate</b>; the original v0.2 program previously evaluated the same abstract policy under a different, less restrictive local policy and produced some approvals. These represent different rules, not a contradiction in the same execution.')

h('3. The mathematics compiled into original paceval graphs')
h2('3.1 Boolean algebra')
p('For binary inputs, the expressions use OR(a,b) = a + b - a*b, AND(a,b) = a*b and NOT(a) = 1 - a. In particular, a correlated compromise uses C_eff = C + S - C*S and L_eff = L + S - L*S. These arithmetic expressions are valid only when the inputs are explicitly verified as binary. The complete generated formula strings are exported, not hidden behind C++ helper predicates.')
h2('3.2 Declared-path functions')
p('Let p range over all declared policy branches; U_p(t) is a binary unlock condition, K_p the credential set, c_k the compromised predicate and a_k the availability predicate. The two central graph constructions are:')
p('Unsafe(t) = 1 - Π_p ( 1 - U_p(t) Π_(k∈K_p) c_k )','mono')
p('Available_role(t) = 1 - Π_(p in role) ( 1 - U_p(t) Π_(k∈K_p) a_k )','mono')
p('Unsafe_horizon uses the two-tick look-ahead: U_p(t+2), while owner availability remains evaluated at the current tick. The margin is deadline - 5 ticks, a synthetic budgeting assumption and not a bound on block inclusion time.')
h2('3.3 Runtime gate and decision')
p('Gate = all_declared_paths_require_W × (1 - Unsafe_horizon) × (deadline - 5 > 0) × auth × fresh × version × nonce × link × oracle','mono')
p('When Gate = 0 the decision is HOLD. Otherwise an available normal owner path yields APPROVE; if no normal path is available and a recovery path is unlocked and available, the laboratory action is RECOVER_REQUEST. Otherwise the result remains HOLD. <b>APPROVE</b> is a lab classification, not a real transaction signature. The independent Boolean/integer model evaluates exactly the same declared semantics.')

h('4. Real native mathematical execution')
p('The source `src/cryptoshield.cpp` uses the actual paceval Linux 4.25 C ABI through the vendor shared library. Seven graph handles are created once per policy and reused in multigraph batches. The code checks global and per-output SDK error indications, nonfinite values, invalid interval endpoints and exact Boolean/integer reference mismatches. It writes readable `graph_manifest.csv`, `expressions.txt`, `states.csv` and an execution JSON file for each policy.')
table(['Measured item','Baseline','Mandatory W'],[
    ('Declared paths','2','2'),('Reusable graph handles','7','7'),
    ('State grid / adversarial flags','4,608 + 6','4,608 + 6'),
    ('Native graph-value evaluations','32,298','32,298'),
    ('Batch calls','49','49'),
    ('HOLD','4,614','4,264'),
    ('APPROVE','0','300'),
    ('RECOVER_REQUEST','0','50'),
],[WIDTH*.46,WIDTH*.27,WIDTH*.27])
p('These are output counts under a fixed synthetic enumeration. They cannot be treated as evidence that the Bitcoin system prevents theft, remains available, or satisfies any deployment security level. The raw original v0.2 output (25,440 graph values) is separately archived; the numbers are not added as if they were one experiment.')

h('5. Exact cut sets expose a security/availability tradeoff')
p('Minimal compromise sets are the inclusion-minimal credentials whose complete compromise can satisfy at least one currently unlocked abstract path. Minimal owner-outage sets are the inclusion-minimal credential unavailability sets that make all currently unlocked owner paths unavailable. The checks are exact enumeration over up to five Boolean compromise indicators and four owner availability indicators.')
fig('03_minimal_cutsets.png','Independently enumerated minimal cut sets for ticks 0, 1 and 2. C = curve; H = hash; L = lattice; W = watchdog; S = common cause. The original code and underlying policy CSV determine the sets.',limit=260)
p('At tick 2, the historical baseline includes compromise sets HL and HS that avoid W. The mandatory-W variant has only compromise-path sets including W, but losing W becomes a single-credential owner-outage case. Therefore requiring W in every modeled path is an authorization constraint that can reduce modeled liveness. Reliable independent hardware and a carefully designed recovery mechanism are necessary for real deployments.')

h('6. Trusted Interval Computation and exact rational certification')
p('CryptoShield creates and evaluates real paceval graphs with TINC enabled. For the six security-relevant Boolean/integer functions, the program verifies that the native nominal value equals the independently computed exact reference and that the returned interval contains that reference. Numerical errors, unsupported domains, a missing certificate or any reference mismatch produce no positive grant. The mathematical priority-density expression is evaluated by paceval, while the certification of its finite binary64 enclosure is constructed separately from its bounded exact integer inputs.')
fig('04_tinc_ratio_domain.png','All 605 nonnegative and 2,410 signed integer-quotient inputs are independently certified. The chart summarizes the exact Fraction validations performed on native paceval evaluation records.',limit=255)
p('For integers -120 ≤ value ≤ 120 and 1 ≤ |weight| ≤ 5, with a nonzero denominator, the certificate compares adjacent binary64 endpoints to the exact rational quantity using extended long double multiplication. The code verifies the ABI premise of at least 56 significand bits before accepting the certificate; the product of a 53-bit binary64 significand and a denominator of magnitude at most 5 fits that bound. The independent Python Fraction checks confirm 3,015 / 3,015 exact inclusions and test tight binary64 neighbors. Ten additional negative and boundary tests cover invalid domains and nonfinite/incorrect values.')
p('<b>Scope:</b> the mathematical certificate is specific to these bounded integer ratios and exact Boolean/integer predicates. It does not modify the paceval library, establish a universal interval guarantee for general real formulas or validate a cryptographic primitive. Earlier original experimental evidence remains archived intact for independent research review.')

h('7. Authorized request and laboratory anti-replay')
p('The separate `src/lab_authority.py` example validates HMAC-authenticated evidence with distinct evidence and grant keys. The message binds a session, monotone nonce, timestamp, policy SHA-256, action, opaque intent digest and declared safety/availability data. The nonce state is fsynced and atomically replaced <i>before</i> issuing a laboratory grant. Sixteen tests exercise valid normal/recovery cases, invalid structures, altered messages, replay after process reinitialization, wrong policy, invalid time and absent availability.')
p('<b>Critical limitation:</b> the component trusts the external evidence issuer to supply correct safety and owner-state assertions. It does not authenticate a real node, inspect the UTXO set, validate transaction signatures, enforce an essential signer role, obtain independent time or block a kernel-level adversary. Persistent JSON storage does not prevent rollback by a privileged host, concurrent races or storage erasure. In a real design, protected monotone counters, independently verified intent and physically separate signing would be necessary.')

h('8. Preserved v0.2 recovery optimization')
p('The unchanged original code implements synthetic eight-job portfolio planning with two capacity-limited slots. It compares greedy value/weight density, 17 candidate heuristic orderings and independent exact enumeration of 3^8 abstract assignments, respecting eligibility and slot capacities. The metric is a two-time residual severity proxy, not a monetary loss forecast.')
fig('05_planning_baseline.png','Original v0.2 values reproduced on the genuine original SDK. The value is a synthetic aggregate optimization objective, not Bitcoin transaction value or a speed measurement.',limit=255)
p('The independent original audit checked all 180 selected plans for feasibility and each portfolio against its exact enumerated optimum. The v0.4 policy experiment does not rerun this optimizer under modified real-world fee/confirmation assumptions. A useful next research phase would share an exact versioned eligibility and transaction policy across both evaluator and optimizer, with held-out scenarios and independently verifiable linear/integer programming baselines.')

h('9. Formal checks and independent source validation')
p('The reexecuted v0.2 formal model reports eight negated invariant queries as UNSAT and four modeled counterexamples as SAT, along with 1,536 reachable states and 7,936 directed transitions. These results concern a specific finite policy and an independently defined abstraction. They do <b>not</b> formally verify compiled C++ machine code, vendor libraries, hardware, consensus semantics or an actual Bitcoin Script interpreter.')
p('The new v0.4 release adds 32 independently enumerated cut-set records across the two policy variants and three ticks, full verification of 4,614 recorded outputs per variant, a 3,015-case exact rational certification audit, ten numeric boundary tests and 16 laboratory/unit negative tests. The original v0.2 source and logs are contained unchanged in `data/original_v02.zip`, allowing independent comparison without presenting historical work as newly implemented algorithms.')

h('10. Current public landscape and defendable differentiation')
table(['Public reference','Relevant demonstrated status','What CryptoShield still must validate'],[
('Bitcoin Core / Miniscript','Current descriptor tools and script policy framework.','Verified import and complete spend-path equivalence, including alternate script and key paths.'),
('BIP 360 / BIP 361','Draft proposals at 14 Dec 2026.','Never claim activation; version and reevaluate assumptions upon changes.'),
('Fireblocks PQB','Separate 2026 research construction with reported Bitcoin mainnet experiment.','No automatic transfer of PQ guarantees to CryptoShield; review threat model and feasibility.'),
('Revault / vault research','Watchtowers, cosigners, delayed/recovery policies and risk analysis.','Compare identical protection/liveness assumptions and prove any simpler or stronger contribution.'),
('NIST / runtime assurance','Standardized PQ signatures and crypto agility; formal runtime assurance framework.','Study verification, enforcement and isolation, not only mathematical evaluation.'),
],[113,185,WIDTH-298])
p('The defensible research novelty is a <b>testable integration hypothesis</b>: a versioned, reproducible mathematical runtime covering path cut sets, correlated failure, time horizon and exact recovery prioritization in one audit trail. Cut-set enumeration, post-quantum signatures, watchtowers and constrained optimization are not new individually. Equivalent prior systems or matched simpler baselines would falsify a broad novelty claim.')

h('11. Proposed acceptance gates toward a deployed experiment')
table(['Step','Minimum technical acceptance evidence'],[
('1. Complete UTXO/descriptor mapping','Prove every relevant spending alternative is represented, including key-path, script-path and timelock effects; reject unmodeled paths.'),
('2. Protected required signer','For disposable regtest coins only, show a HOLD denies the essential signature; independently consensus-valid bypass must be tested as a negative example.'),
('3. Trustworthy evidence','Bind actual PSBT / transaction digest, owner intent, verified chain state, policy version, and trusted freshness with durable protected nonce/rollback state.'),
('4. Real recovery semantics','Exercise timelocks, reorgs, network partitions, miner-inclusion uncertainty, fee budgets and liveness constraints.'),
('5. Device boundary','Build and run an actually supported paceval/calculation stack on a separate protected Linux/embedded platform; verify reset/key/state properties.'),
('6. External validation','Compare against independently implemented oracles and matched published alternatives, obtain security review before real-world use.'),
],[130,WIDTH-130])
p('Bitcoin Core binaries are not available in this execution environment. The optional `scripts/regtest_probe.py` reports a blocked/skipped status and deliberately does not pretend to execute a transaction. The original Cortex-M4 artifact is only a cross-compiled object; no MCU, protected signing hardware or paceval MCU runtime has been tested.')

h('12. Reproducibility, licensing and release integrity')
p('The GitHub-style tree contains `README.md`, this English PDF in the root, and the standard `data`, `docs`, `figures`, `results`, `scripts`, `src`, and `validation` directories. Source code is C++17 and Python 3; no fake paceval implementation is present. Every mathematical graph is generated from named explicit formulas, retained in text, and evaluated with the original user-provided licensed library at test time.')
p('To reproduce on Linux x86-64, set `PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so` and execute `bash scripts/run_all.sh`. The private vendor library is intentionally absent from the GitHub package. The v0.2 original is kept in an immutable archival ZIP. See the SHA-256 file manifest, exact CSVs, source notes, numerical audits and the security limitations document. All values in this paper are synthetic unless a specific archival public source is identified. No timing or engine-speed comparisons are presented.')

h('References and primary source trail')
refs=[
('Bitcoin Core','https://bitcoincore.org/en/releases/'),
('Bitcoin Core descriptors','https://github.com/bitcoin/bitcoin/blob/master/doc/descriptors.md'),
('BIP 379 Miniscript','https://github.com/bitcoin/bips/blob/master/bip-0379.mediawiki'),
('BIP 345 OP_VAULT','https://github.com/bitcoin/bips/blob/master/bip-0345.mediawiki'),
('BIP 360 P2MR (Draft)','https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki'),
('BIP 361 migration (Draft)','https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki'),
('Fireblocks PQB research','https://github.com/fireblocks-labs/pqb'),
('Revault practical design','https://github.com/revault/practical-revault'),
('Custody risk formal framework','https://arxiv.org/abs/2102.09392'),
('Presidio public report','https://github.com/presidiobtc/bitcoin-quantum'),
('NIST FIPS 204','https://csrc.nist.gov/pubs/fips/204/final'),
('NIST FIPS 205','https://csrc.nist.gov/pubs/fips/205/final'),
('NIST crypto agility','https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final'),
('NASA formal runtime assurance','https://ntrs.nasa.gov/citations/20230017350'),
('paceval official API','https://paceval.com/api/'),
]
for i,(name,url) in enumerate(refs,1):p(f'{i}. <b>{name}</b>: <link href="{url}" color="#008C86">{url}</link>','small')
p('Source review date: 14 December 2026. Current status of proposals, binaries and standards should be rechecked before practical application. No public repository was edited and no third-party organization endorses this prototype.','small')

doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
print('PDF created:',OUT)
