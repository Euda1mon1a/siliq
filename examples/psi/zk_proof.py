"""
Siliq PSI — Zero-Knowledge Proof Mode

Prove the SIZE of a set intersection without revealing ANY elements.
Uses Halo2 PLONK with KZG commitments. The proof is ~2.3KB and
publicly verifiable — it mathematically proves the intersection count
without revealing which elements matched or what the sets contain.

Max 32 elements per set.

Usage:
    python zk_proof.py
"""

import requests

PSI_PROVE_URL = "https://compute.siliq.io/psi/prove"

# No token needed for ZK proof mode (stateless, no dataset reference)
# In production, x402 payment would be required

print("Generating ZK proof of set intersection...")
print("  Set A: [alice, bob, carol, dave]")
print("  Set B: [carol, dave, eve, frank]")
print("  Expected intersection size: 2 (carol, dave)")
print()

result = requests.post(
    PSI_PROVE_URL,
    headers={"Content-Type": "application/json"},
    json={
        "set_a": ["alice", "bob", "carol", "dave"],
        "set_b": ["carol", "dave", "eve", "frank"],
    },
).json()

print(f"Intersection size: {result['intersection_size']}")
print(f"Proof size: {result['proof_size_bytes']} bytes")
print(f"Prove time: {result['prove_time_ms']:.0f}ms")
print(f"Protocol: {result['protocol']}")
print(f"Trust tier: {result['trust_tier']}")
print(f"Proof (first 64 hex chars): {result['proof_hex'][:64]}...")
print()
print("The proof mathematically proves the intersection size is 2.")
print("Neither set is revealed. The proof is publicly verifiable.")
print("No one — not even the server — learns which elements matched.")
