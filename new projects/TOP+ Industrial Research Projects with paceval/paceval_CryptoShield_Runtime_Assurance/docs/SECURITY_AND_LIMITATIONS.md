# Security boundaries and publication notes

This research project does **not** secure any real Bitcoin funds.

The mandatory-W property is a static condition over explicitly declared paths. It is not a Bitcoin descriptor parser, nor a proof that every economically spendable output requires a signer under an attacker's full capabilities. Off-chain HOLD cannot stop an independently valid transaction. The exact Boolean oracle can only prove the declared finite abstraction.

The separate-process lab authority verifies HMAC-authenticated evidence provided by a trusted laboratory issuer. The issuer is part of the trust base: its safe and availability assertions are **not independently derived from a Bitcoin chain**. Although nonce state is fsynced before granting, rollback via restoring old storage, malicious OS, concurrent writers, and lost storage are not defeated. Real protected hardware and monotonic counters would be needed. No production authorization grants are output.

The original v0.2 policy has an HL recovery path without W; the strict current gate rejects it. The mandatory-W variant strengthens *modeled* authorization but introduces W as a single-point owner-availability dependency. Additionally, treating W as independent from C during systemic elliptic-curve compromise is an assumption, not an engineering fact. A signer using ECC alone would still be vulnerable to a systemic break.

All cryptographic signature experiments in v0.2 are independent lab checks. Native paceval TINC intervals are not formal security proofs and do not implement cryptography. The current research runtime independently certifies every decision output against exact Boolean/integer references and constructs mathematically checked rational intervals only for its bounded integer input domain. Other mathematical expressions, unverified native outputs and unsupported ABIs must not be used to authorize actions. Historical measurements remain in the unmodified research archive.

No real funds, secrets, production credentials, Mainnet transactions, public release, regulatory certification or hardware assurances are performed. Original paceval proprietary runtime is **not included**. This project is research-only.
