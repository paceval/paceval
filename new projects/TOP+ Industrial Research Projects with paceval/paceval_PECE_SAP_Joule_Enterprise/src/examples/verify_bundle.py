"""Offline audit; for genuine trust pin keys and head from an external channel."""
import argparse,json
from pece.audit import replay,verify_receipts

def main():
 p=argparse.ArgumentParser();p.add_argument('bundle');p.add_argument('--decision-key');p.add_argument('--receipt-key');p.add_argument('--head');p.add_argument('--source-key');p.add_argument('--engine-sha');a=p.parse_args();b=json.load(open(a.bundle));dk=a.decision_key or b['public_keys']['decision'];rk=a.receipt_key or b['public_keys']['receipt'];head=a.head or b['head'];sk=a.source_key or b['public_keys']['source'];esh=a.engine_sha or b['engine_sha256'];
 if not(a.decision_key and a.receipt_key and a.head and a.source_key and a.engine_sha):print('DEMO ONLY: using untrusted in-bundle trust anchors')
 for c in b['certificates'].values():replay(c,dk,esh,sk)
 print('verified',len(b['certificates']),'certificates,',len(b['receipts']),'receipts, head',verify_receipts(b['receipts'],rk,b['certificates'],dk,esh,head,sk))
if __name__=='__main__':main()
