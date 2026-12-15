#!/usr/bin/env python3
"""Synthetic binary-world experiment; paceval 4.25 via documented C FFI.
Requires Python 3, numpy, scikit-learn. No fallback to numpy for the engine.
"""
import argparse, ctypes as C, csv, json, time, hashlib
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression

P=C.POINTER(C.c_double); I=C.POINTER(C.c_int); H=C.c_void_p
EPS=1e-12

def sig(x): return 1/(1+np.exp(-x))
def logit(x): return np.log(x/(1-x))
def entropy(x):
    p=np.clip(x,EPS,1-EPS); return -(p*np.log(p)+(1-p)*np.log(1-p))/np.log(2)

def generate(n,seed,cue_accuracy=.97,regime='nominal'):
    rng=np.random.default_rng(seed)
    s=rng.integers(0,2,n); sign=2*s-1
    count=rng.integers(0,7,n); r=rng.uniform(.65,.94,n)
    lo=np.maximum(.501,r-.10); hi=np.minimum(.99,r+.10)
    actual=r if regime=='nominal' else lo if regime=='within_bounds' else np.full(n,.53)
    observed=np.where(rng.random((n,6))<actual[:,None],sign[:,None],-sign[:,None])
    d=(observed*(np.arange(6)[None,:]<count[:,None])).sum(1)
    cue=np.where(rng.random(n)<cue_accuracy,sign,-sign)
    extra=np.where(rng.random(n)<.95,sign,-sign)*logit(.95)
    return dict(s=s,d=d,r=r,lo=lo,hi=hi,cue=cue,extra=extra,count=count,actual=actual)

def features(d): return np.column_stack((d['d']*logit(d['r']),d['cue']))

class Engine:
    def __init__(self,path):
        self.p=C.CDLL(str(Path(path).resolve())); self.handles=[]
        def bind(n,r,a):
            f=getattr(self.p,'pacevalLibrary_'+n);f.restype=r;f.argtypes=a;return f
        self.init=bind('Initialize',C.c_bool,[C.c_char_p]);self.create=bind('CreateComputation',H,[C.c_char_p,C.c_ulong,C.c_char_p,C.c_bool,H]);self.batch=bind('dGetMultipleComputationsResultsExt',C.c_bool,[C.POINTER(H),C.c_ulong,P,C.c_ulong,P,P,P,I]);self.delete=bind('DeleteComputation',C.c_bool,[H]);self.free=bind('Free',C.c_bool,[]);self.err=bind('GetIsError',C.c_bool,[H]);self.version=bind('GetComputationVersionString',C.c_int,[H,C.c_char_p]);assert self.init(None),'init failed'
        self.calls=0;self.evaluations=0;self.successful_evaluations=0;self.seconds=0;self.max_delta=0;self.tinc_checks=0
    def evaluate(self,expressions,variables,data,ref=None,tinc=False):
        data=np.ascontiguousarray(data,dtype=np.float64); n,k=data.shape
        assert k==len(variables.split()); m=len(expressions); hs=[]
        try:
            for exp in expressions:
                h=self.create(exp.encode(),k,variables.encode(),tinc,None)
                if h: hs.append(h)
                assert h and not self.err(h),f'bad formula: {exp}'
            if not hasattr(self,'version_string'):
                b=C.create_string_buffer(1024);self.version(hs[0],b);self.version_string=b.value.decode()
            out=np.full((m,n),np.nan); l=np.full_like(out,np.nan);u=np.full_like(out,np.nan);e=np.full((m,n),-999,dtype=np.int32)
            ptr=lambda a:a.ctypes.data_as(P)
            t=time.perf_counter(); bad=self.batch((H*m)(*hs),m,ptr(data),n,ptr(out),ptr(l) if tinc else None,ptr(u) if tinc else None,e.ctypes.data_as(I));self.seconds+=time.perf_counter()-t
            self.calls+=1;self.evaluations+=m*n
            assert not bad and np.all(e==0) and np.isfinite(out).all(),f'batch errors: {np.unique(e)}; counts {[(i, int(np.sum(e[i]!=0))) for i in range(m)]}; examples {[(i,j,data[j].tolist()) for i,j in zip(*np.where(e!=0))][:8]}'
            self.successful_evaluations+=m*n
            if ref is not None:
                delta=float(np.max(np.abs(out-ref))); self.max_delta=max(delta,self.max_delta)
                np.testing.assert_allclose(out,ref,rtol=2e-10,atol=2e-10)
            if tinc:
                assert np.isfinite(l).all() and np.isfinite(u).all() and np.all(l<=out) and np.all(out<=u)
                if ref is not None: assert np.all(l<=ref+1e-12) and np.all(ref<=u+1e-12)
                self.tinc_checks+=m*n
            return out
        finally:
            for h in hs: self.delete(h)
    def close(self): self.free()

# Stage 1: posterior for evidence and trained model. Stage 2: candidate scores.
F1=['sig(z)','sig(d*ln(r/(1-r)))','sig(d*ln(lo/(1-lo))+a)','sig(d*ln(hi/(1-hi))+a)']
# natural entropy normalized to bits; p bounded away from 0/1 by experiment design
h=lambda p:f'(-{p}*ln({p})-(1-{p})*ln(1-{p}))/ln(2)'
F2=['(1+abs(2*q-1))/2',h('q'),h('p'),'(c*(2*lo-1)+1)/2','(c*(2*hi-1)+1)/2','(1+abs(lo+hi-1)-abs(lo-hi))/2']
# last formula: max(min(lo,hi), min(1-lo,1-hi)) robust score for evidence-selected answer

def calculate(eng,d,model,extra=None,tinc=False):
    a=np.zeros(len(d['s'])) if extra is None else extra
    z=model.decision_function(features(d))/.70 # explicit temperature sharpening stress
    data=np.column_stack((z,d['d'],d['r'],d['lo'],d['hi'],a))
    ref=np.array([sig(z),sig(d['d']*logit(d['r'])),sig(d['d']*logit(d['lo'])+a),sig(d['d']*logit(d['hi'])+a)])
    q,p,lo,hi=eng.evaluate(F1,'z d r lo hi a',data,ref,tinc)
    c=np.where(q>=.5,1.,-1.); candidate=(c>0).astype(int)
    ref2=np.array([np.maximum(q,1-q),entropy(q),entropy(p),(c*(2*lo-1)+1)/2,(c*(2*hi-1)+1)/2,np.maximum(np.minimum(lo,hi),np.minimum(1-lo,1-hi))])
    conf,hq,hp,l,u,best=eng.evaluate(F2,'q p lo hi c',np.column_stack((q,p,lo,hi,c)),ref2,tinc)
    gap=np.maximum(0,hp-hq); bound=np.minimum(l,u); bestcandidate=(lo+hi>=1).astype(int)
    return dict(candidate=candidate,confidence=conf,entropy=hq,gap=gap,heuristic=conf-gap,bound=bound,best=best,bestcandidate=bestcandidate, evidence_lo=lo, evidence_hi=hi)

def stats(y,pred,mask):
    mask=np.asarray(mask,dtype=bool); n=len(y); k=int(mask.sum()); wrong=int(np.sum((y!=pred)&mask)); return dict(n=n,answered=k,wrong=wrong,coverage=k/n,risk=wrong/k if k else None,wrong_per_question=wrong/n)

def top(score,fraction):
    # tie break by fixed pseudorandom order, independent of labels
    rng=np.random.default_rng(42); ids=np.lexsort((rng.random(len(score)),-score)); mask=np.zeros(len(score),bool);mask[ids[:round(fraction*len(score))]]=True;return mask

def take(d,mask): return {k:v[mask] for k,v in d.items()}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--library',required=True);ap.add_argument('--out',default='results');ap.add_argument('--seed-offset',type=int,default=0);args=ap.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    train=generate(20000,101+args.seed_offset); model=LogisticRegression(C=100,max_iter=500).fit(features(train),train['s']); print('learned',model.intercept_,model.coef_,flush=True)
    eng=Engine(args.library); rows=[]; curves=[]; examples=[]
    def add(scenario,method,y,pred,mask,**kw): rows.append(dict(scenario=scenario,method=method,**stats(y,pred,mask),**kw))
    try:
        cal=generate(10000,102+args.seed_offset); vcal=calculate(eng,cal,model)
        # calibration selects score cutoffs for target 50% nominal coverage, no test labels.
        keys=['confidence','heuristic','bound','best']; thresholds={k:float(np.quantile(vcal[k],.50)) for k in keys}
        for name,seed,cue,reg in [('IID',201,.97,'nominal'),('cue_shift',202,.50,'nominal'),('bounded_shift',203,.50,'within_bounds'),('broken_evidence',204,.50,'outside')]:
            d=generate(20000,seed+args.seed_offset,cue,reg); y=d['s']; v=calculate(eng,d,model); pred=v['candidate']; bp=v['bestcandidate']; allmask=np.ones(len(y),bool)
            add(name,'forced',y,pred,allmask);add(name,'confidence_90',y,pred,v['confidence']>=.90);add(name,'gate_90',y,pred,v['bound']>=.90);add(name,'rerank_gate_90',y,bp,v['best']>=.90)
            for k in keys:
                pp=bp if k=='best' else pred
                add(name,k+'_cal50',y,pp,v[k]>=thresholds[k]);add(name,k+'_rank50',y,pp,top(v[k],.50))
                for frac in np.arange(.1,1.01,.1): curves.append(dict(scenario=name,method=k,**stats(y,pp,top(v[k],float(frac)))))
            # request one trusted extra signal ONLY when evidence gate cannot answer.
            ask=v['best']<.90; w=calculate(eng,take(d,ask),model,d['extra'][ask]); pa=bp.copy(); pa[ask]=w['bestcandidate']; ma=~ask;ma[ask]=w['best']>=.90
            add(name,'active_gate_90',y,pa,ma,query_fraction=float(ask.mean()))
            # Iteration 4: active inquiry under an identical 30% query budget.
            # Estimate robust probability of crossing the gate for both hypothetical observations.
            # The realized extra observation is NOT used in choosing which questions to query.
            da=take(d,ask); nn=len(da['s']); ll=logit(.95)
            plus=calculate(eng,da,model,np.full(nn,ll))['best']>=.90
            minus=calculate(eng,da,model,np.full(nn,-ll))['best']>=.90
            elo=v['evidence_lo'][ask]; ehi=v['evidence_hi'][ask]
            ap1=plus.astype(float); am1=minus.astype(float)
            expr=lambda p:f'((0.05+0.9*{p})*ap+(0.95-0.9*{p})*am)'
            a1=expr('lo'); a2=expr('hi')
            gainref=np.minimum((.05+.9*elo)*ap1+(.95-.9*elo)*am1,(.05+.9*ehi)*ap1+(.95-.9*ehi)*am1)
            gain=eng.evaluate([f'({a1}+{a2}-abs({a1}-{a2}))/2'],'lo hi ap am',np.column_stack((elo,ehi,ap1,am1)),gainref[None,:])[0]
            budget=min(int(.30*len(y)),nn)
            for policy,priority in [('random',np.random.default_rng(42).random(nn)),('model_uncertainty',-v['confidence'][ask]),('expected_gain',gain)]:
                chosen=top(priority,budget/nn); pi=bp.copy(); mi=~ask
                idx=np.flatnonzero(ask)[chosen]; pi[idx]=w['bestcandidate'][chosen]; mi[idx]=w['best'][chosen]>=.90
                add(name,'budget30_'+policy,y,pi,mi,query_fraction=len(idx)/len(y))

            # vulnerability analysis: high confidence vs missing evidence (n=0) and a counterexample
            m=(d['count']==0)&(v['confidence']>=.90);add(name,'high_conf_no_evidence',y,pred,m)
            if name=='cue_shift':
                for mask in [(d['count']==0)&(pred!=y)&(v['confidence']>=.90),(v['bound']<.1)&(pred!=y),(v['bound']>=.90)&(pred==y)]:
                    ix=np.flatnonzero(mask)[0];examples.append({k:float(d[k][ix]) for k in ('s','count','d','r','cue')}|{k:float(v[k][ix]) for k in ('candidate','confidence','entropy','gap','bound','best','bestcandidate')})
            print(name,[(r['method'],round(r['coverage'],3),round(r['risk'],3) if r['risk'] is not None else None) for r in rows if r['scenario']==name and r['method'] in ['forced','confidence_90','gate_90','rerank_gate_90','active_gate_90','confidence_rank50','bound_rank50','best_rank50']],flush=True)
        # TINC is experimental for these nonlinear formulas. Record failures, never use failed results.
        tinc_diagnostics=[]
        sub=take(cal,np.arange(len(cal['s']))<256)
        for variant in ('native_sigmoid','explicit_exp'):
            old=F1[:]
            if variant=='explicit_exp': F1[:]=['1/(1+exp(-z))','1/(1+exp(-d*ln(r/(1-r))))','1/(1+exp(-(d*ln(lo/(1-lo))+a)))','1/(1+exp(-(d*ln(hi/(1-hi))+a)))']
            try:
                calculate(eng,sub,model,tinc=True)
                tinc_diagnostics.append({'variant':variant,'status':'pass'})
            except AssertionError as ex:
                tinc_diagnostics.append({'variant':variant,'status':'failed','details':str(ex)})
            finally: F1[:]=old
        # Independent simple TINC smoke test
        x=np.array([[2.,3.],[4.,5.],[6.,7.]])
        eng.evaluate(['ln(x)+y','x*y','sig(y)'],'x y',x,np.array([np.log(x[:,0])+x[:,1],x[:,0]*x[:,1],sig(x[:,1])]),True)
        # deterministic finite hypothesis verification, no learned probability necessary
        vals=np.array([[-4.],[4.],[5.]])
        residual=eng.evaluate(['abs(x*x-16)'],'x',vals,np.array([[0.,0.,9.]]),True)[0]
        mathdemo={'question':'x*x=16; what is x?','candidate_values':vals[:,0].tolist(),'residuals':residual.tolist(),'consistent_candidates':vals[residual<1e-10,0].tolist(),'decision':'multiple solutions; do not assert +4 unless x>=0 is known','scope':'candidate set explicitly supplied; not a general equation solver'}
        meta=dict(seed_offset=args.seed_offset,version=eng.version_string,library_sha256=hashlib.sha256(Path(args.library).read_bytes()).hexdigest(),batch_calls=eng.calls,formula_evaluations=eng.evaluations,successful_batch_formula_evaluations=eng.successful_evaluations,batch_seconds=eng.seconds,max_abs_numpy_delta=eng.max_delta,tinc_checked=eng.tinc_checks,tinc_diagnostics=tinc_diagnostics,train_size=20000,cal_size=10000,test_size_per_regime=20000,learned_coef=model.coef_.tolist(),intercept=model.intercept_.tolist(),temperature=.70,calibration_thresholds=thresholds,examples=examples,math_demo=mathdemo)
        for filename,records in [('metrics.csv',rows),('risk_coverage.csv',curves)]:
            fields=list(dict.fromkeys(k for r in records for k in r));
            with (out/filename).open('w',newline='') as f: wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader();wr.writerows(records)
        (out/'run.json').write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2),flush=True)
    finally: eng.close()
if __name__=='__main__':main()
