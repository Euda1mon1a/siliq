# Constraint Solver Examples

The Siliq Constraint Solver uses OR-Tools CP-SAT to find certified optimal/feasible solutions to constraint satisfaction problems. LLMs can describe solutions — this service *proves* they satisfy all constraints.

## Examples

### basic.py
Simplest possible solver call. Finds x and y where x + y = 7 and x is maximized.

```bash
python basic.py
# Status: optimal
# Solution: {'x': 6, 'y': 1}
# Solve time: 8ms
```

### scheduling.py
Real scheduling optimization with:
- 10 time slots (Mon-Fri, AM/PM)
- 4 workers with availability constraints
- Minimizes changes from previous schedule

```bash
python scheduling.py
# Status: optimal
# Changes from previous: 0
# MON AM  →  bob
# MON PM  →  carol
# ...
```

## API Reference

**Endpoint:** `POST https://compute.siliq.io/solve`
**Price:** $0.01 per solve

### Input Schema
```json
{
  "variables": {
    "var_name": {"type": "int", "min": 0, "max": 100}
  },
  "constraints": [
    {"type": "all_different", "vars": ["x", "y", "z"]},
    {"type": "sum_eq", "vars": ["x", "y"], "value": 10},
    {"type": "less_than", "lhs": "x", "rhs": "z"},
    {"type": "not_equal", "lhs": "a", "rhs": "b"}
  ],
  "objective": {
    "type": "maximize",
    "expression": "x"
  },
  "timeout_seconds": 10
}
```

### Constraint Types
- `all_different` — all listed variables must have different values
- `sum_eq` / `sum_leq` / `sum_geq` — sum of variables equals/less/greater than value
- `less_than` / `greater_than` — pairwise comparison
- `not_equal` — two variables cannot be equal
- `linear` — weighted linear constraint
- `forbidden_assignments` — specific combinations disallowed

### Schedule Optimizer
**Endpoint:** `POST https://compute.siliq.io/solve/schedule`
**Price:** $0.05 per solve

Specialized endpoint for scheduling problems with built-in support for:
- `max_per_day` — limit shifts per day per resource
- `unavailable` — resource unavailability
- `required_coverage` — minimum staffing per slot
- Previous schedule preservation (minimize changes)
