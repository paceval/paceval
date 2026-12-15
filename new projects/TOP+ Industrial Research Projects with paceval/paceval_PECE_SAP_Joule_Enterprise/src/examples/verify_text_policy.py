"""Offline audit; no native library loaded. Pin expected key and approved pack hashes independently."""
import argparse,json
from pathlib import Path
from pece.text_policy import replay,digest
p=argparse.ArgumentParser();p.add_argument('bundle');p.add_argument('--key');p.add_argument('--policy',action='append',default=[]);p.add_argument('--demo',action='store_true',help='Use in-bundle trust for demonstration only');a=p.parse_args();bundle=json.loads(Path(a.bundle).read_text())
if a.demo:
 key=bundle['demo_key_only'];registry=bundle['policy_registry'];print('DEMO TRUST: not an independent trust anchor')
else:
 if not a.key or not a.policy:p.error('supply independently trusted --key and --policy files or explicit --demo')
 key=a.key;registry={}
 for f in a.policy:
  pack=json.loads(Path(f).read_text());registry[digest(pack)]=pack
for cert in bundle['certificates']:replay(cert,key,registry)
print(f"Verified exact math for {len(bundle['certificates'])} signed assessments; no LLM or native runtime invoked.")
