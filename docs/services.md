# Siliq Services Reference

All endpoints at `https://compute.siliq.io`. Payment via x402 USDC on Base or demo JWT tokens.

## Optimization (Staked)

### Constraint Solver
- **Endpoint:** `POST /solve`
- **Price:** $0.01/call
- **Latency:** ~500ms
- **Trust:** Staked + EAS attestation on every invocation

```json
// Request
{
  "variables": {
    "name": {"type": "int", "min": 0, "max": 100}
  },
  "constraints": [
    {"type": "all_different", "vars": ["x", "y", "z"]},
    {"type": "sum_eq", "vars": ["x", "y"], "value": 10},
    {"type": "less_than", "lhs": "x", "rhs": "z"},
    {"type": "not_equal", "lhs": "a", "rhs": "b"},
    {"type": "sum_leq", "vars": ["a", "b"], "value": 15},
    {"type": "sum_geq", "vars": ["a", "b"], "value": 5},
    {"type": "linear", "vars": ["x", "y"], "coefficients": [2, 3], "value": 20}
  ],
  "objective": {"type": "maximize", "expression": "x"},
  "timeout_seconds": 10
}

// Response
{
  "status": "optimal",  // or "feasible", "infeasible", "timeout"
  "solution": {"x": 6, "y": 1},
  "objective_value": 6.0,
  "feasible": true,
  "solve_time_ms": 8
}
```

### Schedule Optimizer
- **Endpoint:** `POST /solve/schedule`
- **Price:** $0.05/call
- **Latency:** ~500ms

```json
// Request
{
  "slots": ["mon_am", "mon_pm", "tue_am"],
  "resources": ["alice", "bob", "carol"],
  "rules": [
    {"type": "max_per_day", "resource": "*", "max": 1},
    {"type": "unavailable", "resource": "alice", "slots": ["mon_am"]}
  ],
  "previous_schedule": {"mon_am": "bob", "mon_pm": "carol"},
  "timeout_seconds": 30
}

// Response
{
  "status": "optimal",
  "schedule": {"mon_am": "bob", "mon_pm": "carol", "tue_am": "alice"},
  "changes_from_previous": 0,
  "solve_time_ms": 12
}
```

## Privacy Primitives (Staked + ZK)

### PSI — Find Matches
- **Endpoint:** `POST /psi/intersect/simple`
- **Price:** $0.02/call
- **Latency:** ~2ms

```json
// Request
{"dataset_id": "demo-sanctions", "elements": ["entity_003", "clean_co"]}

// Response
{"matches": ["entity_003"], "intersection_size": 1, "client_set_size": 2, "server_set_size": 13}
```

### PSI — ZK Proof
- **Endpoint:** `POST /psi/prove`
- **Price:** $0.02/call
- **Latency:** ~178ms
- **Trust:** ZK-verified (Halo2 PLONK KZG)
- **Max:** 32 elements per set

```json
// Request
{"set_a": ["alice", "bob"], "set_b": ["bob", "carol"]}

// Response
{"intersection_size": 1, "proof_hex": "...", "proof_size_bytes": 2304, "protocol": "Halo2-PLONK-KZG"}
```

## Encrypted Compute (FHE Native)

### Encrypted Compare
- **Endpoint:** `POST /fhe/threshold`
- **Price:** $0.002/call
- **Input:** `{"x": int, "y": int}` → `{"greater": bool}`

### Encrypted Addition
- **Endpoint:** `POST /fhe/add`
- **Price:** $0.001/call
- **Input:** `{"x": int, "y": int}` → `{"value": int}`

### Encrypted Multiply
- **Endpoint:** `POST /fhe/multiply`
- **Price:** $0.002/call
- **Input:** `{"x": int, "y": int}` → `{"value": int}`

### Encrypted Rigidity Scorer
- **Endpoint:** `POST /fhe/rigidity`
- **Price:** $0.05/call
- **Input:** `{"old_schedule": int[50], "new_schedule": int[50]}` → `{"hamming_distance": int, "rigidity_score": float}`

### Encrypted Schedule Analyzer
- **Endpoint:** `POST /fhe/time_crystal`
- **Price:** $0.10/call
- **Input:** `{"old_schedule": int[50], "new_schedule": int[50]}` → `{"hamming_distance": int, "per_resident_churn": float[], "rigidity_score": float}`
