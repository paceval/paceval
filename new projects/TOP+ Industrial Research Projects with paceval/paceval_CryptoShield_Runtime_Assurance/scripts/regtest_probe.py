#!/usr/bin/env python3
"""Optional regtest dependency availability probe, NOT a Bitcoin test."""
import shutil,subprocess,sys
b=shutil.which('bitcoind'); c=shutil.which('bitcoin-cli')
if not b or not c:
    print('BLOCKED: bitcoind/bitcoin-cli absent; zero regtest transactions executed')
    raise SystemExit(77)
try:
    x=subprocess.run([b,'-version'],capture_output=True,text=True,timeout=10,check=True)
    print('Bitcoin Core binary is present; version:',x.stdout.splitlines()[0])
    print('BLOCKED: this package contains no verified regtest authorizer or signer enforcement; no transactions attempted')
    raise SystemExit(77)
except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as e:
    print('BLOCKED: unable to probe Bitcoin Core:',e)
    raise SystemExit(77)
