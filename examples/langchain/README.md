# LangChain Integration

Use Siliq's constraint solver as a LangChain Tool. Your agent calls it when it needs verified constraint satisfaction — no guessing.

## Setup

```bash
pip install langchain-core langchain-anthropic requests
```

## solver_tool.py

Two tools ready to use:

```python
from solver_tool import solve_constraints, optimize_schedule

# Use in any LangChain agent
tools = [solve_constraints, optimize_schedule]
llm_with_tools = llm.bind_tools(tools)
```

### solve_constraints
Takes a JSON constraint problem, returns a certified solution. The tool description tells the LLM exactly when and how to use it.

### optimize_schedule
Specialized for scheduling — slots, resources, rules, previous schedule preservation.

## agent_demo.py

Full agent demo: a human asks for an optimal schedule, the agent recognizes it needs certified constraint satisfaction, and calls the Siliq solver.

```bash
export ANTHROPIC_API_KEY=your-key
python agent_demo.py
```

## Why Use a Tool Instead of Prompting?

An LLM asked to "schedule 4 people across 10 slots with these rules" will produce a plausible answer. But it might:
- Double-book someone
- Forget an availability constraint
- Violate a coverage rule
- Miss that the problem is actually infeasible

The solver returns `"status": "optimal"` only when ALL constraints are satisfied. If the problem is infeasible, it says so. No hallucinated schedules.
