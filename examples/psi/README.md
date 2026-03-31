# Private Set Intersection Examples

Find what two datasets have in common without revealing either full dataset.

## Three Trust Levels

| Mode | Endpoint | What's Revealed | Trust | Speed |
|------|----------|----------------|-------|-------|
| **Simple** | `/psi/intersect/simple` | Matching elements (to client) | Staked + EAS | ~2ms |
| **Full ECDH** | `/psi/intersect` | Matching elements (client-side crypto) | Staked + EAS | ~50ms |
| **ZK Proof** | `/psi/prove` | **Nothing** — only the count, with mathematical proof | ZK-verified (Halo2) | ~178ms |

## Examples

### simple.py
Check elements against a demo sanctions list. Server finds matches using ECDH-PSI.

```bash
python simple.py
# Matches found: 3/5
# Flagged elements:
#   - entity_003
#   - entity_007
#   - sanctioned_alpha
```

### zk_proof.py
Generate a ZK proof that two sets have N elements in common — without revealing any elements.

```bash
python zk_proof.py
# Intersection size: 2
# Proof size: 2304 bytes
# Prove time: 178ms
# Protocol: Halo2-PLONK-KZG
```

## Use Cases

- **Sanctions screening** — check customer list against sanctions database without sharing either
- **Patient matching** — find common patients across health systems without exposing PHI
- **Fraud deduplication** — compare transaction patterns across institutions
- **Ad conversion** — measure which ad viewers also purchased, without sharing user data

## ZK Proof Details

The ZK proof mode uses Halo2 PLONK with KZG polynomial commitments (via [zk-psi-verifier](https://github.com/kunalsinghdadhwal/zk-psi-verifier)):

- **Zero-knowledge**: Only the intersection count is revealed
- **Soundness**: Invalid proofs are rejected with overwhelming probability
- **Succinct**: ~2.3KB proof regardless of set sizes
- **Fast**: 178ms on Apple Silicon (M4 Pro)
- **Max set size**: 32 elements (configurable)
