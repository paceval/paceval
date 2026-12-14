#!/usr/bin/env python3
"""Restore original immutable paceval graph texts for reproducible local tests.

The GitHub checkout stores the 221 historical expressions and the 22 extension
expressions in one ZIP. This script checks the archive entry paths and internal
manifest hashes before writing generated (Git-ignored) directories.
"""
from pathlib import Path
import hashlib, json, zipfile
ROOT=Path(__file__).resolve().parents[1]
ZIP=ROOT/'data/paceval_graphs.zip'
DESTS={'functions','audit_v07_functions','audit_v08_functions'}

def prepare():
    with zipfile.ZipFile(ZIP) as z:
        bad=z.testzip()
        if bad is not None: raise ValueError(f'Bad ZIP CRC: {bad}')
        members={}
        for info in z.infolist():
            name=info.filename
            p=Path(name)
            if info.is_dir(): continue
            if p.is_absolute() or '..' in p.parts or len(p.parts)!=2 or p.parts[0] not in DESTS:
                raise ValueError(f'Unsafe archive name: {name}')
            members[name]=z.read(info)
        # Original V0.6 manifests use exact file byte hashes.
        for name,data in members.items():
            if name.startswith('functions/') and name.endswith('manifest.json'):
                for e in json.loads(data):
                    target='functions/'+e['file']
                    if target not in members: raise ValueError(f'Formula missing: {target}')
                    data2=members[target]
                    if hashlib.sha256(data2).hexdigest()!=e['sha256']:
                        raise ValueError(f'Formula hash mismatch: {target}')
                    if len(data2.decode().rstrip('\n'))!=e['characters']:
                        raise ValueError(f'Formula length mismatch: {target}')
        for name,data in members.items():
            dest=ROOT/name
            dest.parent.mkdir(exist_ok=True,parents=True)
            if dest.exists() and dest.read_bytes()!=data:
                raise ValueError(f'Existing modified file will not be overwritten: {dest}')
            if not dest.exists(): dest.write_bytes(data)
    print(f'Unpacked and checked {len(members)} original formula / manifest files.')
    return len(members)
if __name__=='__main__': prepare()
