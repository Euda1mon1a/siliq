#!/bin/bash
# Siliq — curl examples for every endpoint
# Run: bash curl-examples.sh

set -e

echo "=== Siliq Service Examples ==="
echo ""

# Get demo tokens
echo "--- Getting demo tokens ---"
SOLVER_TOKEN=$(curl -s -X POST "https://siliq.io/api/try" -H "Content-Type: application/json" -d '{"agentId":21653}' | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
SCHEDULE_TOKEN=$(curl -s -X POST "https://siliq.io/api/try" -H "Content-Type: application/json" -d '{"agentId":21654}' | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
PSI_TOKEN=$(curl -s -X POST "https://siliq.io/api/try" -H "Content-Type: application/json" -d '{"agentId":21655}' | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")
echo "Tokens acquired."
echo ""

# 1. Constraint Solver
echo "--- 1. Constraint Solver ($0.01/call) ---"
curl -s -X POST https://compute.siliq.io/solve \
  -H "Authorization: Bearer $SOLVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "variables": {
      "x": {"min": 1, "max": 10},
      "y": {"min": 1, "max": 10}
    },
    "constraints": [
      {"type": "sum_eq", "vars": ["x", "y"], "value": 7}
    ],
    "objective": {"type": "maximize", "expression": "x"}
  }' | python3 -m json.tool
echo ""

# 2. Schedule Optimizer
echo "--- 2. Schedule Optimizer ($0.05/call) ---"
curl -s -X POST https://compute.siliq.io/solve/schedule \
  -H "Authorization: Bearer $SCHEDULE_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "slots": ["mon_am", "mon_pm", "tue_am", "tue_pm"],
    "resources": ["alice", "bob", "carol"],
    "rules": [
      {"type": "max_per_day", "resource": "*", "max": 1}
    ]
  }' | python3 -m json.tool
echo ""

# 3. PSI — Simple (find matches)
echo "--- 3. PSI Simple ($0.02/call) ---"
curl -s -X POST https://compute.siliq.io/psi/intersect/simple \
  -H "Authorization: Bearer $PSI_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": "demo-sanctions",
    "elements": ["entity_003", "sanctioned_alpha", "clean_company"]
  }' | python3 -m json.tool
echo ""

# 4. PSI — ZK Proof (prove intersection count only)
echo "--- 4. PSI ZK Proof ($0.02/call) ---"
curl -s -X POST https://compute.siliq.io/psi/prove \
  -H "Content-Type: application/json" \
  -d '{
    "set_a": ["alice", "bob", "carol"],
    "set_b": ["bob", "carol", "dave"]
  }' | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(json.dumps({k: v for k, v in d.items() if k != 'proof_hex'}, indent=2))
print(f'  proof_hex: {d[\"proof_hex\"][:64]}... ({d[\"proof_size_bytes\"]} bytes)')
"
echo ""

# 5. Service Discovery
echo "--- 5. Discovery Endpoints ---"
echo "MCP Server:"
curl -s https://mcp.siliq.io | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'  {d[\"name\"]} v{d[\"version\"]} — {len(d[\"tools\"])} tools')"
echo ""
echo "JSON API:"
curl -s "https://siliq.io/api/agents" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'  {d[\"total\"]} services available')"
echo ""
echo "Health:"
curl -s https://compute.siliq.io/solve/health | python3 -m json.tool

echo ""
echo "=== All endpoints responding ==="
