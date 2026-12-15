"""Synthetic deterministic kernels only, NOT full PECE policies or certificates."""
import argparse,json
from pathlib import Path
import numpy as np
from pece.native import Native
CASES=[('finance','amount limit already exposure collateral',('limit-amount-already','collateral-exposure'),[[2000,10000,5000,3500,4000],[6000,10000,5000,5500,4000]],[[3000,500],[-1000,-1500]]),('inventory','stock incoming order demand safety capacity',('stock+incoming+order-demand-safety','capacity-stock-incoming-order'),[[50,20,40,90,10,150],[50,20,5,90,10,150],[50,20,100,90,10,150]],[[10,40],[-25,75],[70,-20]]),('thermal','temp rpm uncertainty limit',('limit-temp-0.00000025*(rpm*rpm-8000*8000)-uncertainty',),[[65,10000,8,90],[65,12000,8,90]],[[8],[-3]])]
def main():
 p=argparse.ArgumentParser();p.add_argument('--lib',required=True);p.add_argument('--out',default='results/cross_domain.json');a=p.parse_args();results=[]
 for name,vars,formulas,rows,expected in CASES:
  with Native(a.lib,formulas,vars) as e:
   values=e.evaluate(rows).T;np.testing.assert_allclose(values,expected,rtol=0,atol=1e-8);r=dict(domain=name,formulas=formulas,variables=vars,rows=rows,margins=values.tolist(),pass_all=np.all(values>=0,axis=1).tolist(),outputs=e.outputs);results.append(r);print(name,r['pass_all'])
 Path(a.out).write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
