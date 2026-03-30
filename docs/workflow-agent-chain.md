# Workflow: Composing a 3-Service Agent Chain

> An agent composes three Siliq services in sequence to solve a problem none of them could solve alone. This demonstrates V3 composition using only V2 infrastructure — no escrow contracts needed.

## The Scenario

A scheduling agent needs to:
1. **Optimize** a new schedule (constraint solver)
2. **Measure disruption** from the old schedule (encrypted rigidity scorer)
3. **Analyze churn** per resident (encrypted schedule analyzer)

Each step feeds into the next. The agent orchestrates, Siliq services compute.

## The Chain

```
Agent (orchestrator)
  │
  ├─ Step 1: POST compute.siliq.io/solve/schedule     → optimal schedule      ($0.05)
  │           Input: slots, resources, rules, previous_schedule
  │           Output: { schedule, changes_from_previous, status }
  │
  ├─ Step 2: POST compute.siliq.io/fhe/rigidity        → rigidity score       ($0.05)
  │           Input: old_schedule (int[50]), new_schedule (int[50])
  │           Output: { hamming_distance, rigidity_score }
  │           Note: both schedules encrypted — server never sees assignments
  │
  └─ Step 3: POST compute.siliq.io/fhe/time_crystal    → per-resident churn   ($0.10)
             Input: old_schedule (int[50]), new_schedule (int[50])
             Output: { hamming_distance, per_resident_churn[], rigidity_score }
             Note: most complex FHE circuit, ~5s latency

Total cost: $0.20 per full analysis
Total latency: ~6s (solver 500ms + rigidity 3.2s + analyzer 5s, steps 2+3 can run in parallel)
```

## Why Composition Matters

No single service does all three:
- The solver finds the **optimal** schedule but can't measure disruption on encrypted data
- The rigidity scorer measures **disruption** but can't optimize schedules
- The schedule analyzer provides **per-resident detail** but can't solve constraints

Together they answer: "What's the best schedule, how much does it disrupt the current one, and which residents are most affected?" — with mathematical guarantees on optimality (solver) and privacy guarantees on the data (FHE).

## Implementation

### Using Claude Code with Siliq MCP

```
Human: "Generate next month's schedule, minimize disruption, and tell me which
        residents get moved the most. Use the solver for optimization and the
        encrypted analyzers for the disruption analysis."

Claude:
  1. Calls invoke_service(21654) → gets endpoint + schema for Schedule Optimizer
  2. POSTs to /solve/schedule → gets optimal schedule
  3. Encodes schedules as integer arrays (resident → int mapping)
  4. Calls invoke_service(21651) → gets endpoint for Encrypted Rigidity
  5. POSTs to /fhe/rigidity → gets overall disruption score
  6. Calls invoke_service(21652) → gets endpoint for Encrypted Schedule Analyzer
  7. POSTs to /fhe/time_crystal → gets per-resident churn metrics
  8. Synthesizes: "Schedule optimized. 3 changes from previous. Rigidity: 0.94.
     Most affected: Alice (2 slot changes), Bob (1 change). Carol and Dave unchanged."
```

### Using Python SDK

```python
from siliq import Client

client = Client(token="eyJ...")  # or Client(private_key="0x...")

# Step 1: Optimize schedule
schedule = client.invoke("schedule-optimizer",
    slots=["mon_am", "mon_pm", "tue_am", "tue_pm", "wed_am", "wed_pm"],
    resources=["alice", "bob", "carol", "dave"],
    rules=[{"type": "max_per_day", "resource": "*", "max": 1}],
    previous_schedule={"mon_am": "bob", "mon_pm": "carol", ...}
)

# Step 2: Measure disruption (encrypted)
rigidity = client.invoke("encrypted-rigidity",
    old_schedule=[1, 2, 0, 3, 1, 0],   # integer-encoded
    new_schedule=[1, 2, 0, 3, 1, 0]     # from solver output
)

# Step 3: Per-resident analysis (encrypted)
analysis = client.invoke("encrypted-schedule-analyzer",
    old_schedule=[1, 2, 0, 3, 1, 0],
    new_schedule=[1, 2, 0, 3, 1, 0]
)

print(f"Status: {schedule['status']}")
print(f"Changes: {schedule['changes_from_previous']}")
print(f"Rigidity: {rigidity['rigidity_score']}")
print(f"Per-resident churn: {analysis['per_resident_churn']}")
```

### Using curl

```bash
# Step 1: Solve
SCHEDULE=$(curl -s -X POST https://compute.siliq.io/solve/schedule \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"slots":["mon_am","mon_pm","tue_am","tue_pm","wed_am","wed_pm"],"resources":["alice","bob","carol","dave"],"rules":[{"type":"max_per_day","resource":"*","max":1}]}')

echo "$SCHEDULE" | python3 -m json.tool

# Step 2: Rigidity (encrypted) — runs in parallel with step 3
curl -s -X POST https://compute.siliq.io/fhe/rigidity \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"old_schedule":[1,2,0,3,1,0],"new_schedule":[1,2,0,3,1,0]}' &

# Step 3: Full analysis (encrypted)
curl -s -X POST https://compute.siliq.io/fhe/time_crystal \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"old_schedule":[1,2,0,3,1,0],"new_schedule":[1,2,0,3,1,0]}'

wait  # both complete
```

## What This Proves

1. **Services compose** — solver output feeds FHE input without new contracts
2. **Trust tiers mix** — staked solver + FHE-native analyzers in one workflow
3. **Privacy is preserved** — the solver sees slot/resource names, but the FHE services never see who is assigned where
4. **Cost is predictable** — $0.20 per full analysis, pay per use
5. **V3 isn't required** — agent-chain composition works today with V2 per-invocation services

## Relation to V3

This chain is manually orchestrated by the agent. V3 adds:
- **Escrow**: client deposits $0.20 upfront, released after all 3 steps complete
- **Session keys**: hired agent gets a scoped budget to call all 3 services
- **Reputation**: after completion, client rates the orchestrating agent

But the core utility — composing verified + private compute — works now.
