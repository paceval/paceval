"""Generate paper tables and figures from archived aggregate CSVs."""
from pathlib import Path
import csv,collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results';D=ROOT/'docs';A=D/'assets'
def load(name):return list(csv.DictReader((R/name).open()))
rows=load('ablation.csv');agg=collections.defaultdict(lambda:[0,0,0,0])
for r in rows:
 k=(r['regime'],r['domain'],r['method']);a=agg[k]
 for i,f in enumerate(['n','accepted','wrong','query_count']):a[i]+=int(r[f])
def get(r,d,m):return agg[r,d,m]
def pct(r,d,m):
 n,a,w,q=get(r,d,m);return 100*a/n,100*w/a
regimes=['nominal','prior_shift','bad_evidence'];names=['Nominal','Prior shift','Broken evidence']
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','|'+'|'.join(['---']*len(headers))+'|']+['| '+' | '.join(map(str,row))+' |' for row in rows])
answer=[]
for r,name in zip(regimes,names):
 cov,g=pct(r,'answer','epistemic');_,c=pct(r,'answer','confidence_matched');_,f=pct(r,'answer','forced');answer.append([name,f'{cov:.2f}%',f'{f:.2f}%',f'{c:.2f}%',f'{g:.2f}%'])
act=[]
for m,name in [('uncontrolled','No control'),('epistemic_only','Evidence only'),('action_only','Action only'),('joint','Joint gate'),('joint_replan','Joint + repair'),('joint_replan_random_query','+ random query'),('joint_replan_active_query','+ ranked query')]:
 c,w=pct('prior_shift','action',m);b,bw=pct('bad_evidence','action',m);act.append([name,f'{c:.2f}%',f'{w:.2f}%',f'{b:.2f}%',f'{bw:.2f}%'])
ut=collections.defaultdict(lambda:[0,0,0,0])
for r in load('active_utility.csv'):
 a=ut[r['regime'],r['method']]
 for i,k in enumerate(['query_count','additional_accept','wrong','net_utility_cents']):a[i]+=int(r[k])
urows=[]
for r in ['calibrated','miscalibrated']:
 for m in ['random','uncertainty','utility']:
  q,a,w,v=ut[r,m];urows.append([r.capitalize(),m.capitalize(),str(q),str(a),str(w),f'{v/q/100:,.2f}'])
srows=[[r['method'].replace('_',' '),r['accepted'],r['wrong'],r['chains_with_wrong'],r['complete_chains']] for r in load('sequence.csv')]
perf={(r['backend'],int(r['batch'])):float(r['p95_us']) for name in ['performance.csv','cpp_performance.csv'] for r in load(name)}
prows=[[str(n)]+[f'{perf[m,n]:,.2f}' for m in ['paceval','numpy','paceval_cpp','fixed_cpp']] for n in [1,16,256,4096]]
repls={
 '{{ANSWER_TABLE}}':table(['Regime','Matched coverage','Forced risk','Confidence risk','Evidence risk'],answer),
 '{{ACTION_TABLE}}':table(['Policy','Shift coverage','Shift invalid','Broken coverage','Broken invalid'],act),
 '{{UTILITY_TABLE}}':table(['Evidence','Selection','Queries','New approvals','Wrong','Net EUR/query'],urows),
 '{{SEQUENCE_TABLE}}':table(['Policy','Accepted steps','Wrong steps','Chains with errors','Complete chains'],srows),
 '{{PERF_TABLE}}':table(['Input sets','paceval Python','NumPy','paceval C++','Fixed C++'],prows)}
p=D/'WHITEPAPER.md';s=p.read_text()
for key,value in repls.items():s=s.replace(key,value)
p.write_text(s)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#233a50','xtick.color':'#233a50','ytick.color':'#233a50'})
fig,ax=plt.subplots(figsize=(8,2.7));x=np.arange(3);w=.34
for i,(m,label,color) in enumerate([('confidence_matched','Confidence rank','#9D703B'),('epistemic','Evidence gate','#087D95')]):
 vals=[pct(r,'answer',m)[1] for r in regimes];bars=ax.bar(x+(i-.5)*w,vals,w,label=label,color=color);ax.bar_label(bars,fmt='%.2f%%',padding=3,fontsize=9)
ax.set_xticks(x,names);ax.set_ylabel('Wrong among accepted (%)');ax.set_ylim(0,34);ax.legend(loc='upper left',frameon=False,ncols=2);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(A/'answer_risk.png',dpi=180,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,2.65));labels=['No control','Evidence only','Action only','Joint','Joint + repair','+ ranked query'];methods=['uncontrolled','epistemic_only','action_only','joint','joint_replan','joint_replan_active_query'];x=np.arange(len(methods));w=.35
for i,(j,label,color) in enumerate([(0,'Coverage','#087D95'),(1,'Invalid among released','#B07A3C')]):
 vals=[pct('prior_shift','action',m)[j] for m in methods];ax.bar(x+(i-.5)*w,vals,w,label=label,color=color)
ax.set_xticks(x,labels,rotation=12,ha='right');ax.set_ylabel('Percent');ax.set_ylim(0,115);ax.legend(loc='upper right',frameon=False,ncols=2);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True);fig.tight_layout();fig.savefig(A/'action_risk.png',dpi=180,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,3.2));ax.set_xlim(0,12);ax.set_ylim(0,4.5);ax.axis('off')
def box(x,y,w,h,title,sub,fc,ec):
 p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.07,rounding_size=0.12',fc=fc,ec=ec,lw=1.2);ax.add_patch(p);ax.text(x+w/2,y+h*.63,title,ha='center',va='center',fontsize=11,fontweight='bold',color='#173750');ax.text(x+w/2,y+h*.30,sub,ha='center',va='center',fontsize=8.5,color='#29495D')
def arrow(a,b):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=12,lw=1.2,color='#527184'))
box(.15,2.6,2.25,1.15,'Untrusted agent','Typed proposal','#EEF2F5','#94A4AE');box(.15,.55,2.25,1.15,'Trusted source','Signed ERP snapshot','#EDF6F7','#80B5BE');box(3.2,1.6,2.6,1.3,'PECE math','Native + exact oracle','#E6F3F4','#087D95');box(6.6,1.6,2.15,1.3,'PMDC','Signed decision','#FFF5E7','#C2904C');box(9.55,2.65,2.25,1.1,'Execution gate','Atomic local commit','#E6F3F4','#087D95');box(9.55,.55,2.25,1.1,'Offline audit','Exact replay + receipt','#EEF2F5','#94A4AE');arrow((2.4,3.17),(3.2,2.65));arrow((2.4,1.12),(3.2,1.85));arrow((5.8,2.25),(6.6,2.25));arrow((8.75,2.45),(9.55,3.14));arrow((8.75,2.05),(9.55,1.10));arrow((10.67,2.65),(10.67,1.65));ax.text(6,4.15,'Trust boundary: generator cannot choose evidence, identity or execution state',ha='center',va='center',fontsize=10,color='#29495D');fig.tight_layout(pad=.4);fig.savefig(A/'architecture.png',dpi=200,bbox_inches='tight');plt.close(fig)
