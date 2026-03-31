"""
Siliq Schedule Optimizer — Scheduling Example

Optimize a work schedule with coverage, fairness, and conflict constraints.
The solver returns a verified optimal schedule that satisfies ALL rules.

An LLM can describe a schedule — this service proves it's valid.

Usage:
    python scheduling.py
"""

import requests

SILIQ_API = "https://siliq.io/api/try"
SCHEDULE_URL = "https://compute.siliq.io/solve/schedule"

# Get demo token
token = requests.post(SILIQ_API, json={"agentId": 21654}).json()["token"]

# Define the scheduling problem
schedule_request = {
    "slots": [
        "mon_am", "mon_pm",
        "tue_am", "tue_pm",
        "wed_am", "wed_pm",
        "thu_am", "thu_pm",
        "fri_am", "fri_pm",
    ],
    "resources": ["alice", "bob", "carol", "dave"],
    "rules": [
        # Nobody works more than 1 slot per day
        {"type": "max_per_day", "resource": "*", "max": 1},
        # Alice is unavailable Monday
        {"type": "unavailable", "resource": "alice", "slots": ["mon_am", "mon_pm"]},
        # Bob is unavailable Friday
        {"type": "unavailable", "resource": "bob", "slots": ["fri_am", "fri_pm"]},
    ],
    # Minimize changes from last week's schedule
    "previous_schedule": {
        "mon_am": "bob",
        "mon_pm": "carol",
        "tue_am": "alice",
        "tue_pm": "dave",
        "wed_am": "bob",
        "wed_pm": "alice",
        "thu_am": "carol",
        "thu_pm": "dave",
        "fri_am": "alice",
        "fri_pm": "carol",
    },
    "timeout_seconds": 30,
}

print("Optimizing schedule...")
result = requests.post(
    SCHEDULE_URL,
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    json=schedule_request,
).json()

print(f"\nStatus: {result['status']}")
print(f"Changes from previous: {result.get('changes_from_previous', 'N/A')}")
print(f"Solve time: {result.get('solve_time_ms', 'N/A')}ms")

if result.get("schedule"):
    print("\nOptimized Schedule:")
    print("-" * 40)
    for slot, resource in sorted(result["schedule"].items()):
        day, period = slot.split("_")
        print(f"  {day.upper():>3} {period.upper():<3}  →  {resource}")
