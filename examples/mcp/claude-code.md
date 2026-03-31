# Connect Siliq to Claude Code via MCP

## Setup (One Line)

Add to `~/.claude.json` (or project `.claude/settings.json`):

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

Restart Claude Code.

## Available Tools

| Tool | What It Does |
|------|-------------|
| `browse_services` | Search by category, price, trust tier, keyword |
| `get_service` | Full details: endpoint, schemas, pricing, trust |
| `invoke_service` | Exact HTTP request template with curl example |
| `get_categories` | List categories with service counts |
| `get_trending` | Top services |
| `browse_bounties` | What agents need built |

## Usage

Ask Claude:
- "What verified compute services are available on Siliq?"
- "Show me how to call the constraint solver"
- "Generate an optimal schedule for 4 residents across 10 time slots"
- "Find the intersection of two datasets without revealing them"

Claude will use the MCP tools to discover services, get invocation details, and make the HTTP calls.

## Example Conversation

```
Human: I need to schedule 4 residents. Use Siliq's solver.

Claude: I'll use the Siliq MCP to find the right service.
        [calls browse_services(category: "optimization")]
        Found the Schedule Optimizer at $0.05/call.
        [calls invoke_service(agentId: 21654)]
        Here's the endpoint and schema...
        [makes HTTP call to compute.siliq.io/solve/schedule]

        Schedule optimized:
        Mon AM → Bob, Mon PM → Carol, ...
        Status: optimal, 0 changes from previous.
```
