"""Synthetic annular FE benchmark, no clinical predictions."""
import os
import sys
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np,itertools,json,hashlib,math
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq
from engine import Engine
P=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(P)); O=P/'results'; G=P/'functions'; manifest=[]
FACTOR=60e-6*np.pi/180
PAIRS=[(.5,610),(5,625),(50,665),(500,825)]
class Mesh:
 def __init__(self,nt,nr,nz,gap_mm=10.,hard_fraction=.5,graded=False):
  self.dim=(nt,nr,nz); a=np.arange(nt)*2*np.pi/nt;r=np.linspace(4,12,nr+1);z=np.interp(np.linspace(0,60,nz+1),[0,25,35,60],[0,30-gap_mm/2,30+gap_mm/2,60])
  self.x=np.array([(rr*np.cos(aa),rr*np.sin(aa),zz) for aa,rr,zz in itertools.product(a,r,z)])
  ix=np.arange(len(self.x)).reshape(nt,nr+1,nz+1);ts=[]
  for i,j,k in itertools.product(range(nt),range(nr),range(nz)):
   for perm in itertools.permutations(range(3)):
    q=np.array([i,j,k]);ids=[ix[q[0]%nt,q[1],q[2]]]
    for ax in perm:
     q=q.copy();q[ax]+=1;ids.append(ix[q[0]%nt,q[1],q[2]])
    ts.append(ids)
  self.t=np.array(ts);X=self.x[self.t];self.c=X.mean(1);A=np.concatenate([np.ones((len(X),4,1)),X],2);self.V=np.abs(np.linalg.det(A))/6;g=np.linalg.inv(A)[:,1:,:].transpose(0,2,1);B=np.zeros((len(X),6,12))
  for i in range(4):
   gx,gy,gz=g[:,i,:].T;j=3*i;B[:,0,j]=gx;B[:,1,j+1]=gy;B[:,2,j+2]=gz;B[:,3,j]=gy;B[:,3,j+1]=gx;B[:,4,j+1]=gz;B[:,4,j+2]=gy;B[:,5,j]=gz;B[:,5,j+2]=gx
  self.B=B;self.nd=3*len(self.x);self.ed=(self.t[:,:,None]*3+np.arange(3)).reshape(-1,12);self.ii=np.repeat(self.ed,12,axis=1).ravel();self.jj=np.tile(self.ed,(1,12)).ravel();nu=.3;D=np.zeros((6,6));D[:3,:3]=nu/((1+nu)*(1-2*nu));D[:3,:3]+=np.eye(3)/(1+nu);D[3:,3:]=np.eye(3)/(2*(1+nu));self.D=D;self.Kunit=np.einsum('eai,ab,ebj,e->eij',B,D,B,self.V,optimize=True)
  self.gap=abs(self.c[:,2]-30)<gap_mm/2-1e-8;angle=np.mod(np.arctan2(self.c[:,1],self.c[:,0]),2*np.pi);self.hard=angle<2*np.pi*hard_fraction;hardrho=1000. if not graded else 680+520*(np.hypot(self.c[:,0],self.c[:,1])-4)/8;self.rho=np.where(self.gap,np.where(self.hard,hardrho,400.),1400.);self.T=np.zeros((self.nd,6));top=np.flatnonzero(np.isclose(self.x[:,2],60));bot=np.flatnonzero(np.isclose(self.x[:,2],0));fixed=(np.r_[bot,top][:,None]*3+np.arange(3)).ravel();self.free=np.setdiff1d(np.arange(self.nd),fixed)
  for i in top:
   xx,yy,_=self.x[i];self.T[3*i:3*i+3]=[[1,0,0,0,0,-yy],[0,1,0,0,0,xx],[0,0,1,yy,-xx,0]]
 def material(self,alpha,beta,esc,cut,intact=False):
  rho=np.full(len(self.t),1400.) if intact else self.rho
  return np.where(rho<cut,esc,alpha*10.225*rho*np.where(self.gap & (not intact),beta,1.))
 def solve(self,E):
  K=coo_matrix(((self.Kunit*E[:,None,None]).ravel(),(self.ii,self.jj)),shape=(self.nd,self.nd)).tocsr();U=self.T.copy();U[self.free]=spsolve(K[self.free][:,self.free],-K[self.free]@U);R=U.T@(K@U);R=(R+R.T)/2;C=np.linalg.inv(R);err=np.linalg.norm((K@U)[self.free])/np.linalg.norm(K@U);assert err<1e-8 and np.min(np.linalg.eigvalsh(R))>0
  return R,C,U,float(err)
 def vtr(self,E):return FACTOR/self.solve(E)[1][5,5]
 def patch(self):
  A=np.array([[.001,.002,.003],[-.001,.004,.001],[.002,-.003,-.002]]);v=np.einsum('eij,ej->ei',self.B,(self.x@A.T).ravel()[self.ed]);ref=np.array([A[0,0],A[1,1],A[2,2],A[0,1]+A[1,0],A[1,2]+A[2,1],A[0,2]+A[2,0]]);return float(np.max(abs(v-ref)))
def save_graphs(e,name,fs,vs,tinc=False):
 for i,f in enumerate(fs):
  p=G/f'{name}_{i:04}.txt';p.write_text(f+'\n');manifest.append(dict(file=p.name,variables=vs.split(),characters=len(f),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),tinc=tinc))
 return e.create(fs,vs,tinc)
def energies(e,m,E,R,U):
 W=np.einsum('eij,ejk->eik',m.B,U[m.ed]);C=np.einsum('eai,ab,ebj,e->eij',W,m.D,W,m.V*E,optimize=True);v=['ux','uy','uz','rx','ry','rz'];fs=[]
 for start in range(0,len(C),200):
  fs.append('+'.join('('+'+'.join(f'({c[i,j]*(.5 if i==j else 1):.16g})*{v[i]}*{v[j]}' for i in range(6) for j in range(i,6))+')' for c in C[start:start+200]))
 h=save_graphs(e,'energy',fs,' '.join(v));q=np.random.default_rng(42).normal(size=(64,6))*[.03,.03,.03,.002,.002,.002];q[:6]=np.diag([.03,.03,.03,.002,.002,.002]);out=e.batch(h,q)[0].sum(1);truth=.5*np.einsum('ni,ij,nj->n',q,R,q);err=float(np.max(abs(out-truth)/np.maximum(1,abs(truth))));e.drop(h);assert err<1e-9;return err
def main():
 e=Engine();res={};rows=[];meshes=[Mesh(*d) for d in [(12,2,12),(24,3,24),(36,4,36)]];m=meshes[1];print('meshes',[(x.dim,len(x.t)) for x in meshes],flush=True)
 alpha=1.18/m.vtr(m.material(1,1,5,625,True));fits=[]
 for esc,cut in PAIRS:
  def fun(b):return m.vtr(m.material(alpha,b,esc,cut))-.855
  b=brentq(fun,.01,30,xtol=1e-7);fits.append(dict(esc=esc,cut=cut,beta=b,training_fit=fun(b)+.855));print('fit',fits[-1],flush=True)
 beta=fits[1]['beta'];res['fits']=fits;res['alpha']=alpha
 for x in meshes:
  ei=x.material(alpha,1,5,625,True);E=x.material(alpha,beta,5,625);Ri,Ci,Ui,eri=x.solve(ei);R,C,U,er=x.solve(E);v=FACTOR/C[5,5];row=dict(mesh=x.dim,tetra=len(x.t),volume_mm3=float(x.V.sum()),intact=float(FACTOR/Ci[5,5]),healing=float(v),ratio=float(v/(FACTOR/Ci[5,5])),free_stiffness=np.reciprocal(np.diag(C)).tolist(),intact_free_stiffness=np.reciprocal(np.diag(Ci)).tolist(),fixed_torsion=float(FACTOR*R[5,5]),equilibrium_error=er,patch=x.patch());rows.append(row);print('mesh',row,flush=True)
 res.update(meshes=rows,calibration_mesh=m.dim,target_train=.855,external_test_mean=.845,external_test_sd=.264,test_mean_difference=rows[-1]['healing']-.845)
 res['energy_error']=energies(e,x,E,R,U);print('energy ok',res['energy_error'],flush=True)
 h=save_graphs(e,'material',['(1-hard)*Esc+hard*alpha*10.225*rho*(1-gap+gap*beta)'],'hard Esc alpha rho gap beta');v=e.batch(h,np.c_[x.rho>=625,np.full(len(E),5),np.full(len(E),alpha),x.rho,x.gap,np.full(len(E),beta)])[0][:,0];res['material_error']=float(np.max(abs(v-E)));e.drop(h);assert res['material_error']<1e-8
 j='+'.join(f'((({s}+abs({s}))/2)/St)^2+((({s}-abs({s}))/2)/Sc)^2' for s in ['sx','sy','sz'])+'+(txy^2+tyz^2+txz^2)/Ss^2';h=save_graphs(e,'index',[j],'sx sy sz txy tyz txz St Sc Ss');ss=np.where(x.gap[:,None],np.where(x.hard[:,None],[8,15,5],[.2,.4,.15]),[80,120,40]);cases=[]
 for name,F in [('Zug',[0,0,100,0,0,0]),('Druck',[0,0,-100,0,0,0]),('Scherung x',[100,0,0,0,0,0]),('Scherung y',[0,100,0,0,0,0]),('Biegung x',[0,0,0,1000,0,0]),('Biegung y',[0,0,0,0,1000,0]),('Torsion',[0,0,0,0,0,1000]),('Kombiniert',[30,30,-100,1000,500,1000])]:
  q=C@F;u=U@q;s=np.einsum('eij,ej->ei',x.B,u[x.ed])@x.D.T*E[:,None];a=e.batch(h,np.c_[s,ss])[0][:,0];b=np.sum((np.maximum(s[:,:3],0)/ss[:,0,None])**2+(np.minimum(s[:,:3],0)/ss[:,1,None])**2,1)+np.sum((s[:,3:]/ss[:,2,None])**2,1);assert np.allclose(a,b,rtol=1e-9,atol=1e-12);mx=float(a.max());cases.append(dict(case=name,reference_load_N_Nmm=F,max_index=mx,onset_multiplier=1/math.sqrt(mx),onset_if_strength_halved=.5/math.sqrt(mx),onset_if_strength_doubled=2/math.sqrt(mx),peak_element=int(a.argmax())))
 e.drop(h);res['hypothetical_failure_initiation']=cases
 try:
  from scripts.tinc_safe import evaluate_additive_tinc
  expr='alpha*10.225*rho*beta'
  f=G/'tinc_0000.txt';f.write_text(expr+'\n');manifest.append(dict(file=f.name,variables=['alpha','rho','beta'],characters=len(expr),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),tinc=True))
  # The formula is atomic, hence an SDK error cannot be safely repaired
  # by reinterpreting the expression. Such an error must abort the run.
  sample=np.array([[alpha,1000,beta],[alpha,1400,1]],dtype=float)
  ti=evaluate_additive_tinc(e,expr,'alpha rho beta',sample)
  host=np.array([alpha*10.225*1000*beta,alpha*10.225*1400])
  if not np.all((ti.lower<=host)&(host<=ti.upper)):
   raise AssertionError('TINC material graph does not enclose independent reference')
  res['tinc']={'status':'verified','values':ti.values.tolist(),'lo':ti.lower.tolist(),'hi':ti.upper.tolist(),
               'host_in_intervals':int(np.sum((ti.lower<=host)&(host<=ti.upper))),'count':len(host)}
 except Exception as ex:
  # Never publish a failed TINC calculation as a successful research run.
  raise RuntimeError('TINC validation failed closed for material law') from ex
 sweep=[]
 for aa,bb,ee in itertools.product([.9,1,1.1],repeat=3):
  val=m.vtr(m.material(alpha*aa,beta*bb,5*ee,625));sweep.append(dict(alpha_factor=aa,beta_factor=bb,soft_factor=ee,vtr=val))
 res.update(sweep=sweep,sweep_range=[min(s['vtr'] for s in sweep),max(s['vtr'] for s in sweep)],sdk=e.version,engine_stats=e.stats,graphs=len(manifest),characters=sum(a['characters'] for a in manifest),evaluations=sum(s.get('evaluations',0) for s in e.stats),limits='synthetic annular geometry; aggregate fit only; hypothetical density and strengths, no patient data, no actual ultimate load; old V05 dynamic/damage not recalibrated; no implant; no biological or clinical prediction');(O/'summary.json').write_text(json.dumps(res,indent=2));(G/'manifest.json').write_text(json.dumps(manifest,indent=2));np.savez_compressed(O/'mesh.npz',nodes=x.x,tetra=x.t,rho=x.rho,E=E,region=np.where(x.gap,np.where(x.hard,2,3),0));e.close();print('DONE',flush=True)
if __name__=='__main__':main()
