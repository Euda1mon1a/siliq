"""
Siliq Private Set Intersection — Simple Example

Check which of your elements appear in a server-side dataset
without the server revealing its full dataset.

Uses a pre-loaded demo sanctions list (13 entities).

Usage:
    python simple.py
"""

import requests

SILIQ_API = "https://siliq.io/api/try"
PSI_URL = "https://compute.siliq.io/psi/intersect/simple"

# Get demo token
token = requests.post(SILIQ_API, json={"agentId": 21655}).json()["token"]

# Check these elements against the demo sanctions list
my_elements = [
    "entity_003",        # In sanctions list
    "entity_007",        # In sanctions list
    "sanctioned_alpha",  # In sanctions list
    "clean_company_a",   # Not in list
    "clean_company_b",   # Not in list
]

print(f"Checking {len(my_elements)} elements against sanctions list...")

result = requests.post(
    PSI_URL,
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    json={
        "dataset_id": "demo-sanctions",
        "elements": my_elements,
    },
).json()

print(f"\nMatches found: {result['intersection_size']}/{result['client_set_size']}")
print(f"Server dataset size: {result['server_set_size']}")
print(f"Compute time: {result['compute_time_ms']}ms")
print(f"Protocol: {result['protocol']}")
print(f"Attestation: {result.get('attestation', 'N/A')}")

if result.get("matches"):
    print(f"\nFlagged elements:")
    for match in result["matches"]:
        print(f"  - {match}")
