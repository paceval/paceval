"""Third iteration: equal torsion does not identify all modes; principal-stress index, TINC check, density input audit."""
from benchmark import *
from scipy.ndimage import map_coordinates
r=json.loads((O/'summary.json').read_text());g=json.loads((O/'geometry_sensitivity.json').read_text());alpha=r['alpha'];e=Engine();records=[]
# Different spatial morphologies, identical torsion training target; beta is nuisance parameter.
for gap,frac,esc,cut in [(3,.5,5,625),(17,.75,500,825)]:
 m=Mesh(24,3,24,gap,frac,True)
 def f(b):return m.vtr(m.material(alpha,b,esc,cut))-.855
 beta=brentq(f,.05,30,xtol=1e-8); E=m.material(alpha,beta,esc,cut);R,C,U,err=m.solve(E);records.append(dict(gap=gap,bridge=frac,Esc=esc,threshold=cut,beta=beta,VTR=float(FACTOR/C[5,5]),stiffness=np.reciprocal(np.diag(C)).tolist()));print(records[-1],flush=True)
# Best geometry from second iteration, long energy functions evaluated with native paceval.
b=g['selected'];m=Mesh(24,3,24,b['gap_mm'],b['bridge_fraction'],True);E=m.material(alpha,1,b['Esc'],b['threshold']);R,C,U,_=m.solve(E);W=np.einsum('eij,ejk->eik',m.B,U[m.ed]);Q=np.einsum('eai,ab,ebj,e->eij',W,m.D,W,m.V*E,optimize=True);vs=['ux','uy','uz','rx','ry','rz'];fs=[]
for start in range(0,len(Q),200):fs.append('+'.join('('+'+'.join(f'({c[i,j]*(.5 if i==j else 1):.16g})*{vs[i]}*{vs[j]}' for i in range(6) for j in range(i,6))+')' for c in Q[start:start+200]))
h=save_graphs(e,'selected_energy',fs,' '.join(vs));qs=np.random.default_rng(2026).normal(size=(64,6))*[.03,.03,.03,.002,.002,.002];ys=e.batch(h,qs)[0].sum(1);ref=.5*np.einsum('ni,ij,nj->n',qs,R,qs);err=float(np.max(abs(ys-ref)/np.maximum(1,abs(ref))));assert err<1e-9;e.drop(h)
# TINC evaluation of the same complete expression, followed by a
# mathematically justified additive-block fallback ONLY if native TINC fails.
# TINC failure on an atomic block is fatal, not silently hidden in metadata.
from scripts.tinc_safe import evaluate_additive_tinc
f0=G/'selected_energy_tinc_0000.txt';f0.write_text(fs[0]+'\n')
manifest.append(dict(file=f0.name, variables=vs, characters=len(fs[0]),
                     sha256=hashlib.sha256(f0.read_bytes()).hexdigest(),tinc=True))
tires=evaluate_additive_tinc(e,fs[0],' '.join(vs),qs[:8],max_terms_per_piece=25)
ref0=.5*np.einsum('ni,ij,nj->n',qs[:8],Q[:200].sum(0),qs[:8])
if not bool(np.all((tires.lower<=ref0)&(ref0<=tires.upper))):
 raise AssertionError('TINC energy graph bounds do not contain FE reference for all fixed test points')
ti=dict(status='verified', method=tires.method, pieces=tires.pieces,
        characters=len(fs[0]), point_intervals=bool(np.all(tires.lower<=tires.values)&np.all(tires.values<=tires.upper)),
        host_in_intervals=int(np.sum((tires.lower<=ref0)&(ref0<=tires.upper))),
        count=len(tires.values), max_width=float(np.max(tires.upper-tires.lower)))
# Explicit scanner calibration on synthetic CT volume, input coordinates in mm, nearest trilinear; real CT must be segmented and registered first.
shape=(41,41,71);origin=np.array([-20.,-20.,-5.]); spacing=np.array([1.,1.,1.]);axes=[origin[i]+np.arange(shape[i])*spacing[i] for i in range(3)];X,Y,Z=np.meshgrid(*axes,indexing='ij');hu=500+2*X+3*Y+4*Z;coords=(m.c-origin)/spacing;H=map_coordinates(hu,coords.T,order=1,mode='constant',cval=np.nan);truth=500+2*m.c[:,0]+3*m.c[:,1]+4*m.c[:,2];assert np.allclose(H,truth,atol=1e-10)
h=save_graphs(e,'ct_density',['c0+c1*HU'],'c0 c1 HU');density=e.batch(h,np.c_[np.full(len(H),100),np.full(len(H),.8),H])[0][:,0];assert np.allclose(density,100+.8*truth,atol=1e-9);e.drop(h)
# Frame-invariant isotropic onset law in principal stress space. Not calibrated, no strength predictions.
j='+'.join(f'((({s}+abs({s}))/2)/St)^2+((({s}-abs({s}))/2)/Sc)^2' for s in ['s1','s2','s3'])+'+((s3-s1)/(2*Ss))^2';h=save_graphs(e,'principal_index',[j],'s1 s2 s3 St Sc Ss');ss=np.where(m.gap[:,None],np.where((m.rho>=b['threshold'])[:,None],[8,15,5],[.2,.4,.15]),[80,120,40]);cases=[]
for name,F in [('Zug',[0,0,100,0,0,0]),('Druck',[0,0,-100,0,0,0]),('Scherung x',[100,0,0,0,0,0]),('Scherung y',[0,100,0,0,0,0]),('Biegung x',[0,0,0,1000,0,0]),('Biegung y',[0,0,0,0,1000,0]),('Torsion',[0,0,0,0,0,1000]),('Kombiniert',[30,30,-100,1000,500,1000])]:
 u=U@(C@F);s=np.einsum('eij,ej->ei',m.B,u[m.ed])@m.D.T*E[:,None];A=s[:,[[0,3,5],[3,1,4],[5,4,2]]];p=np.linalg.eigvalsh(A);vals=e.batch(h,np.c_[p,ss])[0][:,0];ref=np.sum((np.maximum(p,0)/ss[:,0,None])**2+(np.minimum(p,0)/ss[:,1,None])**2,1)+((p[:,2]-p[:,0])/(2*ss[:,2]))**2;assert np.allclose(vals,ref,rtol=1e-9,atol=1e-12); rot=np.array([[0.,-1,0],[1,0,0],[0,0,1]]);pr=np.linalg.eigvalsh(rot@A@rot.T);assert np.allclose(p,pr,rtol=1e-8,atol=1e-10);cases.append(dict(case=name,reference_load=F,max_index=float(vals.max()),onset_factor=float(1/np.sqrt(vals.max())),rotation_principal_stress_max_error=float(np.max(abs(pr-p)))))
e.drop(h);(G/'additional_manifest.json').write_text(json.dumps(manifest,indent=2));(O/'additional.json').write_text(json.dumps(dict(equal_torsion_cases=records,energy_error=err,energy_characters=sum(map(len,fs)),tinc=ti,ct_test={'synthetic':True,'interpolation_max_error':float(np.max(abs(H-truth))),'calibration_max_error':float(np.max(abs(density-100-.8*truth)))},principal_onset_cases=cases,engine_stats=e.stats),indent=2));e.close();print('DONE additional',flush=True)
