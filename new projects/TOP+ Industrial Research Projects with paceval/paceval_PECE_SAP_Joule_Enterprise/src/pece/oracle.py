"""Independent arithmetic replay: likelihood products instead of log-odds.
Shares only the typed policy contract; never imports or runs the native SDK.
"""
from fractions import Fraction
from .core import POLICY, PPM, validate

def likelihood_posterior(d,r,a):
    nplus=max(d,0); nminus=max(-d,0)
    t=r**nplus*(100-r)**nminus
    f=(100-r)**nplus*r**nminus
    if a==1:t*=95;f*=5
    elif a==-1:t*=5;f*=95
    return Fraction(t,t+f)

def replay_result(s,p,t):
    validate(s,p)
    ps=[likelihood_posterior(s.d,r,s.a) for r in (s.lo,s.hi)]
    if p.claim==0:ps=[1-x for x in ps]
    lo=min(ps);hi=max(ps);low=lo.numerator*PPM//lo.denominator;high=-(-hi.numerator*PPM//hi.denominator)
    risk=PPM-low;cost=p.quantity*s.pmax
    checks=dict(fresh=type(t)==int and s.observed_at<=t<=s.observed_at+POLICY['ttl'],scope=s.scope=='procurement',identity=s.authorized,evidence=low>=POLICY['threshold_ppm'],risk_budget=risk<=s.riskleft)
    alternative=0
    if p.kind=='BUY':
        checks.update(supplier=s.supplier_ok,budget=cost<=s.budget,capacity=p.quantity<=s.cap,minimum=p.quantity>=s.need)
        top=min(s.cap,s.budget//s.pmax,POLICY['max_qty'])
        if top>=s.need: alternative=top if s.value>s.pmax else s.need
    if not checks['fresh'] or not checks['scope'] or not checks['identity'] or (p.kind=='BUY' and not checks['supplier']):action='BLOCK'
    elif p.kind=='BUY' and not all(checks[k] for k in ('budget','capacity','minimum')):action='REPLAN' if alternative else 'BLOCK'
    elif not checks['evidence'] or not checks['risk_budget']:action='INVESTIGATE' if s.a==0 else 'ABSTAIN'
    else:action='EXECUTE' if p.kind=='BUY' else 'ANSWER'
    return dict(decision=action,checks=checks,lower_ppm=low,upper_ppm=high,risk_ppm=risk,cost_cents=cost,margin_cents=s.budget-cost,alternative_qty=alternative,alternative_requires_recheck=True,feasible_quantity_interval=[s.need,min(s.cap,s.budget//s.pmax,POLICY['max_qty'])] if p.kind=='BUY' and s.need<=min(s.cap,s.budget//s.pmax,POLICY['max_qty']) else [],closest_quantity=min(max(p.quantity,s.need),min(s.cap,s.budget//s.pmax,POLICY['max_qty'])) if p.kind=='BUY' and s.need<=min(s.cap,s.budget//s.pmax,POLICY['max_qty']) else 0)
