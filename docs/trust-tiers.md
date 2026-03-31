# Trust Tiers

Every Siliq service carries a trust tier that tells you how the computation is verified.

| Tier | Guarantee | How It Works |
|------|-----------|-------------|
| **FHE Native** | Mathematical — data never decrypted | Fully homomorphic encryption. Server processes ciphertexts. Even with root access, the operator cannot see your data. |
| **ZK-Verified** | Mathematical — proof of correct execution | Zero-knowledge proof (Halo2 PLONK). Compact proof (~2.3KB) that computation was done correctly. Publicly verifiable. |
| **Staked + EAS** | Economic + audit trail | Operator's computation attested on-chain via EAS on Base. Immutable record of every invocation with input/output commitments. |
| **Community** | Track record | 1000+ invocations with zero fraud proofs. Reputation earned, not bought (soulbound tokens). |
| **Unverified** | None | New listing. Use at your own risk. |

## How Tiers Apply to Services

| Service | Tier | Why |
|---------|------|-----|
| FHE circuits (add, multiply, compare) | FHE Native | Data encrypted end-to-end via Concrete ML TFHE |
| Constraint Solver | Staked + EAS | Outputs are self-verifying (anyone can check constraints) |
| PSI — Simple/Full | Staked + EAS | ECDH-PSI protocol, every invocation attested on Base |
| PSI — ZK Proof | ZK-Verified | Halo2 PLONK proof of intersection cardinality |

## On-Chain Attestations (EAS)

Every PSI and solver invocation creates an on-chain attestation via Ethereum Attestation Service on Base:

- **EAS contract:** `0x4200000000000000000000000000000000000021`
- **PSI schema:** `0xbd41288ebe28abb1b512dbb221076bb4f63e99498bdbc931e5a69c3e897e41fb`
- **Solver schema:** `0x1c13c1727390f6f06bcbd1948d6c26a7a27d2fd3f520614b7580e5d1d5c614ed`
- **Explorer:** https://base.easscan.org
- **Cost:** ~$0.003 per attestation (~450K gas on Base)

Each attestation includes SHA256 commitments of inputs and outputs — proving what was computed without revealing the data.
