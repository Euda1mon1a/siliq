"""
Siliq Constraint Solver as a LangChain Tool

Wraps the Siliq constraint solver as a LangChain Tool that any agent can use.
When your agent needs to solve a constraint satisfaction problem (scheduling,
allocation, optimization), it calls this tool instead of guessing.

Requirements:
    pip install langchain-core requests

Usage:
    from solver_tool import SiliqSolverTool
    tool = SiliqSolverTool()
    result = tool.invoke({"problem": "..."})
"""

import json
import requests
from langchain_core.tools import tool


def _get_token(agent_id: int = 21653) -> str:
    """Get a free demo token (10 calls, 24h)."""
    resp = requests.post("https://siliq.io/api/try", json={"agentId": agent_id})
    return resp.json()["token"]


# Cache token at module level
_TOKEN = None


def _token():
    global _TOKEN
    if _TOKEN is None:
        _TOKEN = _get_token()
    return _TOKEN


@tool
def solve_constraints(problem_json: str) -> str:
    """Solve a constraint satisfaction problem and return a CERTIFIED optimal/feasible solution.

    Use this tool when you need to find values for variables that satisfy a set of
    constraints. Unlike generating a solution with an LLM, this tool PROVES the
    solution is valid — every constraint is checked mathematically.

    Input: JSON string with:
    - variables: dict of {name: {min: int, max: int}}
    - constraints: list of constraint objects (types: all_different, sum_eq, sum_leq, sum_geq, less_than, greater_than, not_equal)
    - objective (optional): {type: "minimize"|"maximize", expression: "variable_name"}

    Output: JSON with status ("optimal", "feasible", "infeasible"), solution dict, and solve time.

    Example input:
    {"variables": {"x": {"min": 1, "max": 10}, "y": {"min": 1, "max": 10}}, "constraints": [{"type": "sum_eq", "vars": ["x", "y"], "value": 7}], "objective": {"type": "maximize", "expression": "x"}}
    """
    try:
        problem = json.loads(problem_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON input"})

    result = requests.post(
        "https://compute.siliq.io/solve",
        headers={
            "Authorization": f"Bearer {_token()}",
            "Content-Type": "application/json",
        },
        json=problem,
    )

    return result.text


@tool
def optimize_schedule(schedule_json: str) -> str:
    """Optimize a work schedule with coverage, fairness, and conflict constraints.

    Use this tool when you need to assign people to time slots with rules like
    "nobody works more than 1 shift per day" or "Alice is unavailable Monday."
    The solver finds the optimal assignment and minimizes changes from a previous schedule.

    Input: JSON string with:
    - slots: list of time slot names (e.g. ["mon_am", "mon_pm", "tue_am"])
    - resources: list of people/resources (e.g. ["alice", "bob", "carol"])
    - rules: list of constraint rules (types: max_per_day, unavailable, required_coverage)
    - previous_schedule (optional): dict of {slot: resource} to minimize changes from

    Output: JSON with status, schedule assignment, and number of changes.
    """
    try:
        schedule = json.loads(schedule_json)
    except json.JSONDecodeError:
        return json.dumps({"error": "Invalid JSON input"})

    result = requests.post(
        "https://compute.siliq.io/solve/schedule",
        headers={
            "Authorization": f"Bearer {_token()}",
            "Content-Type": "application/json",
        },
        json=schedule,
    )

    return result.text


# Export both tools
SiliqSolverTool = solve_constraints
SiliqScheduleTool = optimize_schedule
