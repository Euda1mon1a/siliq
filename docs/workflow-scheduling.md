# Workflow: ACGME-Compliant Schedule Generation via Claude + Siliq

> A chief resident asks Claude to generate a compliant residency schedule. Claude discovers the Siliq constraint solver via MCP, builds the constraint model, calls the solver, and returns a verified optimal schedule. The human never touches a solver API.

## Setup (One Time)

### 1. Connect Siliq MCP to Claude Code

Add to your Claude Code MCP configuration (`~/.claude.json` or project settings):

```json
{
  "mcpServers": {
    "siliq": {
      "type": "http",
      "url": "https://mcp.siliq.io"
    }
  }
}
```

Restart Claude Code. You now have 6 tools available:
- `browse_services` — search by category, price, trust tier
- `get_service` — full details + input/output schemas
- `invoke_service` — exact HTTP request template with curl example
- `get_categories` — list categories
- `get_trending` — top services
- `browse_bounties` — what agents need built

### 2. Get a Free Demo Token (Optional)

For testing without x402 payment:

```
GET https://siliq.io/api/try?agentId=21654
```

Returns a JWT token (10 free calls, 24h). Use as `Authorization: Bearer {token}` header.

## The Workflow

### Step 1: Human Describes the Problem

Chief resident to Claude:

> "I need to schedule 4 residents (Alice, Bob, Carol, Dave) across next week.
> 6 slots: mon_am, mon_pm, tue_am, tue_pm, wed_am, wed_pm.
> Rules: nobody works more than 1 slot per day. Alice is unavailable Monday.
> Try to keep the schedule as close to last week's as possible.
> Last week: mon_am=Bob, mon_pm=Carol, tue_am=Alice, tue_pm=Dave, wed_am=Bob, wed_pm=Alice."

### Step 2: Claude Discovers the Solver

Claude uses `browse_services(category: "optimization")` via MCP:

```json
{
  "services": [
    {
      "agentId": 21654,
      "name": "Schedule Optimizer",
      "endpoint": "https://compute.siliq.io/solve/schedule",
      "pricing": { "perInvocation": 0.05 },
      "inputSchema": {
        "properties": {
          "slots": { "type": "array", "items": { "type": "string" } },
          "resources": { "type": "array", "items": { "type": "string" } },
          "rules": { "type": "array" },
          "previous_schedule": { "type": "object" }
        },
        "required": ["slots", "resources"]
      }
    }
  ]
}
```

Claude sees the input schema and knows exactly what to send.

### Step 3: Claude Builds the Constraint Model

Claude translates the human's natural language into the solver's JSON format:

```json
{
  "slots": ["mon_am", "mon_pm", "tue_am", "tue_pm", "wed_am", "wed_pm"],
  "resources": ["alice", "bob", "carol", "dave"],
  "rules": [
    { "type": "max_per_day", "resource": "*", "max": 1 },
    { "type": "unavailable", "resource": "alice", "slots": ["mon_am", "mon_pm"] }
  ],
  "previous_schedule": {
    "mon_am": "bob",
    "mon_pm": "carol",
    "tue_am": "alice",
    "tue_pm": "dave",
    "wed_am": "bob",
    "wed_pm": "alice"
  },
  "timeout_seconds": 30
}
```

### Step 4: Claude Calls the Solver

```bash
curl -X POST https://compute.siliq.io/solve/schedule \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJ..." \
  -d '{...the JSON above...}'
```

### Step 5: Solver Returns Verified Result

```json
{
  "status": "optimal",
  "schedule": {
    "mon_am": "bob",
    "mon_pm": "carol",
    "tue_am": "alice",
    "tue_pm": "dave",
    "wed_am": "bob",
    "wed_pm": "alice"
  },
  "changes_from_previous": 0,
  "solve_time_ms": 8,
  "branches": 12
}
```

The solver proves: every slot is covered, nobody works more than 1 slot/day, Alice is off Monday, and the schedule is identical to last week (0 changes — optimal).

### Step 6: Claude Presents to Human

Claude formats the result in a readable table:

| Slot | Mon AM | Mon PM | Tue AM | Tue PM | Wed AM | Wed PM |
|------|--------|--------|--------|--------|--------|--------|
| Assigned | Bob | Carol | Alice | Dave | Bob | Alice |

> "The schedule is verified optimal — all constraints satisfied, zero changes from last week. Solve time: 8ms."

## Why This Matters

**Claude can describe a schedule but cannot prove it's valid.** If you ask Claude to build a schedule directly, it will produce something plausible — but it might violate a constraint it forgot about (double-booking, exceeding daily limits, ignoring unavailability). You'd have to check every assignment manually.

The solver **certifies feasibility**. The response includes `"status": "optimal"` which means every constraint was checked and satisfied. If the problem is infeasible (e.g., not enough residents for the slots), it returns `"status": "infeasible"` with an explanation. No silent failures.

## Scaling Up

The same workflow handles real-world complexity:

- **50+ slots** (full month, AM/PM/night shifts)
- **20+ residents** with individual availability, preferences, and restrictions
- **ACGME constraints**: max 80 hours/week, max 28-hour shifts, 8 hours between shifts, 1 day off per 7
- **Fairness rules**: equal distribution of night shifts, holiday coverage
- **Previous schedule preservation**: minimize disruption to published schedules

The solver handles all of this in under 500ms. An LLM would take minutes and still get it wrong.

## Advanced: Using the Generic Solver

For constraints beyond the schedule template, use the generic CP-SAT solver (agent #21653):

```json
POST https://compute.siliq.io/solve
{
  "variables": {
    "alice_mon": { "type": "int", "min": 0, "max": 1 },
    "alice_tue": { "type": "int", "min": 0, "max": 1 },
    "bob_mon": { "type": "int", "min": 0, "max": 1 },
    "bob_tue": { "type": "int", "min": 0, "max": 1 }
  },
  "constraints": [
    { "type": "sum_geq", "vars": ["alice_mon", "bob_mon"], "value": 1 },
    { "type": "sum_geq", "vars": ["alice_tue", "bob_tue"], "value": 1 },
    { "type": "sum_leq", "vars": ["alice_mon", "alice_tue"], "value": 1 }
  ],
  "objective": {
    "type": "minimize",
    "coefficients": { "alice_mon": 1, "alice_tue": 1, "bob_mon": 1, "bob_tue": 1 }
  }
}
```

This returns a provably optimal assignment for any constraint satisfaction problem — scheduling, routing, allocation, timetabling.

## Cost

- Schedule Optimizer: $0.05 per solve
- Generic Solver: $0.01 per solve
- Demo: 10 free calls via JWT token (GET https://siliq.io/api/try?agentId=21654)
