"""
Siliq Constraint Solver — Basic Example

Solve a constraint satisfaction problem with one HTTP call.
No SDK needed, no wallet, no signup.

Usage:
    python basic.py
"""

import requests

SILIQ_API = "https://siliq.io/api/try"
SOLVER_URL = "https://compute.siliq.io/solve"

# Step 1: Get a free demo token (10 calls, 24h, no signup)
print("Getting demo token...")
token_resp = requests.post(SILIQ_API, json={"agentId": 21653})
token = token_resp.json()["token"]
print(f"Token: {token[:20]}...")

# Step 2: Define a constraint problem
# Find x and y where: x + y = 7, both between 1-10, maximize x
problem = {
    "variables": {
        "x": {"type": "int", "min": 1, "max": 10},
        "y": {"type": "int", "min": 1, "max": 10},
    },
    "constraints": [
        {"type": "sum_eq", "vars": ["x", "y"], "value": 7},
    ],
    "objective": {"type": "maximize", "expression": "x"},
    "timeout_seconds": 10,
}

# Step 3: Solve
print("\nSolving...")
result = requests.post(
    SOLVER_URL,
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    json=problem,
).json()

print(f"Status: {result['status']}")
print(f"Solution: {result['solution']}")
print(f"Objective value: {result.get('objective_value')}")
print(f"Feasible: {result['feasible']}")
print(f"Solve time: {result['solve_time_ms']}ms")

# The answer: x=6, y=1 (maximizes x while x+y=7)
