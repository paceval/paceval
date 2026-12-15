"""Rebuild SAP-style scientific figures from authentic local shadow-study evidence."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT=Path(__file__).resolve().parents[1]
FIG=ROOT/'figures';FIG.mkdir(exist_ok=True)
D=json.loads((ROOT/'results/sap_shadow_v13/report.json').read_text())
BLUE='#0064c8';CYAN='#00a6c8';NAVY='#112e54';GREY='#5d7087';BG='#f5f8fc';RED='#cc4c52';GOLD='#e5a944'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})

# 1: offered maximum quantity, missing data explicitly not scored
results=D['candidate_results']
names=['Incumbent','Low-carbon','Balanced','Low price / high carbon','Low stock','Missing evidence']
qty=[r['max_eligible_quantity'] or 0 for r in results]
fig,ax=plt.subplots(figsize=(11,4.8),dpi=170)
colors=[BLUE,CYAN,'#177c71',GOLD,GREY,RED]
bars=ax.barh(names[::-1],qty[::-1],color=colors[::-1],height=.62)
for i,r in enumerate(results[::-1]):
 y=i
 if r['max_eligible_quantity'] is None:
  label='BLOCK: no source' if r['status']=='BLOCK' else 'NO FEASIBLE QUANTITY'
  ax.text(16,y,label,va='center',color=NAVY,fontweight='bold',fontsize=10)
 else:
  ax.text(r['max_eligible_quantity']+8,y,f"{r['max_eligible_quantity']} units",va='center',color=NAVY,fontweight='bold')
ax.axvline(613,ls='--',c=RED,alpha=.72,label='Original request (613)')
ax.set_xlim(0,690);ax.set_xlabel('Maximum eligible quantity within the fixed synthetic policy (items)')
ax.set_title('Supplier-disruption shadow study: mathematically feasible alternatives',fontsize=14,fontweight='bold',color=NAVY,pad=18)
ax.legend(loc='lower right',frameon=False)
ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
fig.text(.01,.01,'All supplier attributes are hypothetical. Not a real SAP supplier qualification or procurement approval.',fontsize=9,color=GREY)
fig.tight_layout(rect=(0,.06,1,1));fig.savefig(FIG/'supplier_options_v13.png',dpi=180);plt.close(fig)

# 2: Policy changes on an identical snapshot
vs=D['policy_revisions'];fig,ax=plt.subplots(figsize=(8,4.8),dpi=180)
bs=ax.bar(['Version 1','Version 2','Version 3'],[v['failed_rules'] for v in vs],color=['#99bddd','#559dd8',BLUE],width=.52)
for b in bs:ax.text(b.get_x()+b.get_width()/2,b.get_height()+.4,str(int(b.get_height())),ha='center',color=NAVY,fontweight='bold')
ax.set_ylim(0,37);ax.set_ylabel('Rules with a negative margin (out of 129)');ax.set_title('Matched-policy impact at 613 items',fontsize=14,fontweight='bold',color=NAVY)
ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
fig.text(.02,.012,'Identical signed synthetic source snapshot; only the approved mathematical rule texts change.',fontsize=9,color=GREY)
fig.tight_layout(rect=(0,.05,1,1));fig.savefig(FIG/'policy_revision_impact_v13.png',dpi=180);plt.close(fig)

# 3: Carbon margin
q=np.arange(530,621); cap=239683; carbon=329
v1=cap-q*(carbon+62);v3=cap-q*(carbon+93)
fig,ax=plt.subplots(figsize=(9,4.5),dpi=175)
ax.plot(q,v1,label='V1: carboncap - q*(carbon+62)',lw=2.5,c='#3281c6')
ax.plot(q,v3,label='V3: carboncap - q*(carbon+93)',lw=2.5,c='#f08d37')
ax.scatter([613,613,567,568],[0,-19003,409,-13],c=[BLUE,RED,'#12826c',RED],s=55,zorder=4)
ax.axhline(0,c=NAVY,lw=.8);ax.axvline(567,c=GREY,lw=.8,ls='--')
ax.annotate('567: +409',xy=(567,409),xytext=(540,9000),arrowprops={'arrowstyle':'->','color':'#177c71'},color='#177c71',fontsize=11)
ax.annotate('568: -13',xy=(568,-13),xytext=(584,4500),arrowprops={'arrowstyle':'->','color':RED},color=RED,fontsize=11)
ax.set_xlabel('Proposed quantity (items)');ax.set_ylabel('Emissions headroom (g CO2e)')
ax.set_title('A single textual formula change moves the feasible boundary',fontsize=13.5,fontweight='bold',color=NAVY)
ax.legend(frameon=False,fontsize=9);ax.grid(alpha=.15)
fig.tight_layout();fig.savefig(FIG/'carbon_formula_boundary_v13.png',dpi=180);plt.close(fig)

# 4: Architecture diagram; conceptual diagram only.
fig,ax=plt.subplots(figsize=(12,3.8),dpi=170);ax.set_xlim(0,12);ax.set_ylim(0,4);ax.axis('off');fig.patch.set_facecolor(BG);ax.set_facecolor(BG)
nodes=[(0.35,'Trusted SAP data\n(read-only export)',BLUE), (3.15,'Joule agent\ntyped quantity',CYAN), (5.95,'PECE + paceval\n129 math rules',NAVY), (8.75,'Signed dossier\nexact replay',BLUE)]
for x,label,c in nodes:
 ax.add_patch(FancyBboxPatch((x,1.52),2.42,1.06,boxstyle='round,pad=0.1,rounding_size=0.15',fc='white',ec=c,lw=2))
 ax.text(x+1.21,2.05,label,va='center',ha='center',fontsize=11,color=NAVY,weight='medium')
for x in [2.77,5.57,8.37]:
 ax.add_patch(FancyArrowPatch((x,2.06),(x+.36,2.06),arrowstyle='-|>',mutation_scale=19,color=CYAN,lw=2))
ax.text(6,3.15,'Versioned policy + exact independent reference + counterfactual quantity search',ha='center',fontsize=11.2,fontweight='bold',color=NAVY)
ax.text(6,.75,'OUTPUT: HUMAN REVIEW ONLY   |   NO SAP WRITE   |   NO SELF-APPROVED POLICY',ha='center',fontsize=10.4,fontweight='bold',color=RED)
fig.savefig(FIG/'architecture_v13.png',dpi=185,bbox_inches='tight',pad_inches=.25);plt.close(fig)
print('Generated 4 figures from validated local results')
