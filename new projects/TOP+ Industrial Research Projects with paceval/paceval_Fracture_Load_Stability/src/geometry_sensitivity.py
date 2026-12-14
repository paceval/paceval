"""Second iteration: change geometry rather than forcing high material modulus."""
from benchmark import *
from scipy.linalg import eigh
r=json.loads((O/'summary.json').read_text());alpha=r['alpha'];e=Engine();records=[]
for gap in [3,10,17]:
 for frac in [.5,.75,1.]:
  m=Mesh(24,3,24,gap,frac,True)
  for esc,cut in [(5,625),(500,825)]:
   E=m.material(alpha,1,esc,cut);R,C,U,err=m.solve(E);v=FACTOR/C[5,5];records.append(dict(gap_mm=gap,bridge_fraction=frac,Esc=esc,threshold=cut,actual_hard_volume_fraction=float(np.sum(m.V[m.gap&(m.rho>=cut)])/sum(m.V[m.gap])),VTR=float(v),free_stiffness=np.reciprocal(np.diag(C)).tolist()));print(records[-1],flush=True)
# select by training group only; perform unrefit mesh test; report selection bias.
best=min(records,key=lambda a:abs(a['VTR']-.855));ref=[]
for dim in [(12,2,12),(24,3,24),(36,4,36),(48,4,48)]:
 m=Mesh(*dim,best['gap_mm'],best['bridge_fraction'],True);E=m.material(alpha,1,best['Esc'],best['threshold']);R,C,U,err=m.solve(E);ref.append(dict(mesh=dim,tetra=len(m.t),VTR=float(FACTOR/C[5,5]),free_stiffness=np.reciprocal(np.diag(C)).tolist(),equilibrium=err));print('REF',ref[-1],flush=True)
# A separate 6-DOF reduced linear dynamics check with arbitrary modal masses; no clinical impact or fatigue prediction.
# Use selected medium geometry and mass normalized coordinates (translations mm, rotations rad scaled by 10 mm).
m=Mesh(24,3,24,best['gap_mm'],best['bridge_fraction'],True);E=m.material(alpha,1,best['Esc'],best['threshold']);R,C,U,_=m.solve(E);D=np.diag([1,1,1,.1,.1,.1]);K=D@R@D;mass=np.diag([.001,.001,.001,.001,.001,.001]);omega2,V=eigh(K,mass);omega=np.sqrt(omega2);zeta=.05
# paceval force-time graph; time in s, forces N, moments Nmm. Half sine pulse sampled only inside pulse; outside host sets zero.
name=['100*sin(3.141592653589793*t/T)','40*sin(3.141592653589793*t/T)','-200*sin(3.141592653589793*t/T)','600*sin(3.141592653589793*t/T)','300*sin(3.141592653589793*t/T)','800*sin(3.141592653589793*t/T)'];h=save_graphs(e,'pulse',name,'t T');T=.01
from scipy.integrate import solve_ivp
# exact piecewise sinusoidal forcing expression independently evaluated by host integrator; paceval values checked at time grid.
ts=np.linspace(0,T,101);p=e.batch(h,np.c_[ts,np.full(len(ts),T)])[0];a=np.array([100,40,-200,600,300,800]);assert np.allclose(p,np.sin(np.pi*ts[:,None]/T)*a,atol=1e-11);e.drop(h)
def fun(t,y):
 force=a*np.sin(np.pi*t/T) if t<T else np.zeros(6);return np.r_[y[6:],V.T@D@force-2*zeta*omega*y[6:]-omega2*y[:6]]
vals=[]
for tol in [1e-7,1e-9]:
 sol=solve_ivp(fun,[0,.02],np.zeros(12),rtol=tol,atol=tol*1e-3,t_eval=np.linspace(0,.02,501));assert sol.success;vals.append((D@V@sol.y[:6]).T)
err=float(np.max(abs(vals[0]-vals[1]))/np.max(abs(vals[1])));assert err<1e-3
# illustrative Miner damage graph and independent numerical check, no assumed validated S-N curve.
h=save_graphs(e,'fatigue',['n/Nref*(amp/Aref)^b'],'n Nref amp Aref b');X=np.array([[1000,1e6,.5,1,4],[1000,1e6,1,1,4],[1000,1e6,1.5,1,4]]);Y=e.batch(h,X)[0][:,0];assert np.allclose(Y,X[:,0]/X[:,1]*(X[:,2]/X[:,3])**X[:,4]);e.drop(h)
# Optional scanner calibrated density field sampler (no actual CT acquired) is documented separately.
(O/'geometry_sensitivity.json').write_text(json.dumps(dict(records=records,selected=best,refinement=ref,selection='closest training mean, no independent validation',dynamic={'assumed_generalized_mass':.001,'assumed_modal_damping':zeta,'pulse_duration_s':T,'max_abs_generalized_displacement':np.max(abs(vals[1]),axis=0).tolist(),'tolerance_check_rel':err},fatigue={'inputs':X.tolist(),'outputs':Y.tolist()},engine_stats=e.stats),indent=2));(G/'geometry_manifest.json').write_text(json.dumps(manifest,indent=2));e.close();print('DONE geometry',flush=True)
