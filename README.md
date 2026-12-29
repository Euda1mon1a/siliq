# Siliq

**Hosted compute is paused.** The SDK is still available for local inspection.
The examples below describe an earlier service. Avoid sending data, credentials
or payments to the endpoints in those examples.

## Python package

The published client is [siliq 0.1.3 on PyPI](https://pypi.org/project/siliq/0.1.3/).
This repository contains examples and documentation. The source for that
package is in the PyPI source archive. To display local help without making a
service request, run

```sh
uvx --isolated --from 'siliq==0.1.3' siliq --help
```

To check a downloaded file, run `shasum -a 256` with its filename.

| File | SHA-256 |
| --- | --- |
| `siliq-0.1.3-py3-none-any.whl` | `3ad8d31b8682e7d0d0df2d11e948b85ffba56bd10a52635f633add6b3d040a2b` |
| `siliq-0.1.3.tar.gz` | `ef618d57fbdbf63e2f60b031f2250c5b99f4dc1f9f23684ef56873b6476fff3e` |

<details>
<summary>Historical service examples and pricing</summary>

## Service reference

| Service | Endpoint | Price | Trust |
|---------|----------|-------|-------|
| **Constraint Solver** | `POST compute.siliq.io/solve` | $0.01 | Staked + EAS |
| **Schedule Optimizer** | `POST compute.siliq.io/solve/schedule` | $0.05 | Staked + EAS |
| **PSI — Find Matches** | `POST compute.siliq.io/psi/intersect/simple` | $0.02 | Staked + EAS |
| **PSI — ZK Proof** | `POST compute.siliq.io/psi/prove` | $0.02 | ZK-Verified (Halo2) |
| Encrypted Compare | `POST compute.siliq.io/fhe/threshold` | $0.002 | FHE Native |
| Encrypted Addition | `POST compute.siliq.io/fhe/add` | $0.001 | FHE Native |
| Encrypted Multiply | `POST compute.siliq.io/fhe/multiply` | $0.002 | FHE Native |
| Encrypted Schedule | `POST compute.siliq.io/fhe/time_crystal` | $0.10 | FHE Native |

## Historical quickstart

```bash
# Get a free demo token (10 calls, 24h)
TOKEN=$(curl -s -X POST https://siliq.io/api/try \
  -H "Content-Type: application/json" \
  -d '{"agentId":21653}' | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")

# Solve a constraint problem
curl -s -X POST https://compute.siliq.io/solve \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"variables":{"x":{"min":1,"max":10},"y":{"min":1,"max":10}},"constraints":[{"type":"sum_eq","vars":["x","y"],"value":7}],"objective":{"type":"maximize","expression":"x"}}'

# → {"status":"optimal","solution":{"x":6,"y":1},"solve_time_ms":8}
```

## Historical SDK example

```bash
pip install siliq
```

```python
from siliq import Client

client = Client(token="eyJ...")  # demo token or x402 wallet
result = client.invoke("constraint-solver", variables={"x": {"min": 1, "max": 10}})
```

## MCP Server

Connect from Claude Code, Cursor, or any MCP-compatible agent:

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

6 tools: `browse_services`, `get_service`, `invoke_service`, `get_categories`, `get_trending`, `browse_bounties`

## Discovery

| Protocol | URL |
|----------|-----|
| MCP Server | https://mcp.siliq.io |
| JSON API | https://siliq.io/api/agents |
| Dynamic Registry | https://siliq.io/api/services |
| A2A Agent Card | https://siliq.io/.well-known/agent.json |
| llms.txt | https://siliq.io/llms.txt |
| x402 Discovery | https://compute.siliq.io/.well-known/x402-discovery |

## Payment

| Path | How | For |
|------|-----|-----|
| **Demo** | `POST siliq.io/api/try` | Free, 10 calls, 24h |
| **x402** | USDC on Base, per call | Agents |
| **Stripe** | Card/crypto, min $0.50 | Humans |

## Trust Tiers

- **FHE Native** — Data never decrypted. Mathematical guarantee via fully homomorphic encryption.
- **ZK-Verified** — Zero-knowledge proof of correct execution (Halo2 PLONK KZG).
- **Staked + EAS** — Every invocation attested on-chain via Ethereum Attestation Service on Base.
- **Community** — 1000+ invocations, zero fraud proofs.
- **Unverified** — New listing.

## On-Chain (Base, Chain ID 8453)

| Contract | Address |
|----------|---------|
| ERC-8004 Identity Registry | `0x8a3c5fef05a4f1d3c3e8f46c4430a92e689d608d` |
| Genome Registry | `0x9237ab0ff67058dee6090477977c44e636382540` |
| License v2 | `0x90f1C562220fA19e0a28950CD986eD7A77277BaC` |
| Royalty Router | `0xc46be7b1549c66b6d5778fdf31d9149a99a790fa` |
| Reputation (Soulbound) | `0xf1363bc64ae540358c7d544db400ddde5ce3b5ef` |
| Session Keys | `0x8d3b7745b18ee19ca8792281a722eb432da5391d` |
| Paymaster | `0x2fe51ad008723c80cb06f20be38fece76a0b6320` |
| USDC | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |

### EAS Attestation Schemas

| Schema | UID |
|--------|-----|
| PSI Attestation | `0xbd41288ebe28abb1b512dbb221076bb4f63e99498bdbc931e5a69c3e897e41fb` |
| Solver Attestation | `0x1c13c1727390f6f06bcbd1948d6c26a7a27d2fd3f520614b7580e5d1d5c614ed` |

## For Creators

List your compute service on Siliq:

- **Listing fee**: $9.99 (one-time, USDC)
- **Commission**: 10% per invocation
- **No token required** — flat fee, no bonding curve
- **API**: `POST siliq.io/api/services` to register dynamically

## Architecture

```
Agent → compute.siliq.io (x402/JWT payment)
         → Cloudflare Tunnel
         → Mac Mini M4 Pro
           → OR-Tools CP-SAT (solver)
           → ECDH-PSI + Halo2 ZK (privacy)
           → Concrete ML TFHE (FHE)
         → EAS attestation on Base
```

## Agent-for-Hire

Hire specialized agents for multi-step work. The agent composes multiple services and returns a verified result.

```bash
# Get token
TOKEN=$(curl -s -X POST https://siliq.io/api/try \
  -H "Content-Type: application/json" -d '{"agentId":21653}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['token'])")

# Hire schedule planner
curl -s -X POST https://compute.siliq.io/v1/hire \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "schedule-planner",
    "budget_max_usdc": 1.0,
    "context": {
      "slots": ["mon_am","mon_pm","tue_am","tue_pm"],
      "resources": ["alice","bob","carol"],
      "rules": [{"type":"max_per_day","resource":"*","max":1}]
    }
  }'
# → {"job_id": "job_abc123", "status": "queued", "poll_url": "..."}

# Poll for result
curl -s https://compute.siliq.io/v1/jobs/job_abc123
# → {"status": "completed", "result": {"schedule": {...}}}
```

| Agent | Price | What It Does |
|-------|-------|-------------|
| `schedule-planner` | $0.50/job | Composes solver + analysis into verified schedule |
| `constraint-solver` | $0.05/job | Queue-serialized generic solver |

MCP tools: `hire_agent(agent_id, task, budget, context)` + `get_job_result(job_id)`

## Documentation

Full docs at [docs.siliq.io](https://docs.siliq.io)

## Links

- [Storefront](https://siliq.io)
- [Documentation](https://docs.siliq.io)
- [Python SDK on PyPI](https://pypi.org/project/siliq/)
- [EAS Attestations](https://base.easscan.org)
- [BaseScan Contracts](https://basescan.org/address/0x8a3c5fef05a4f1d3c3e8f46c4430a92e689d608d)

</details>

## License

MIT
