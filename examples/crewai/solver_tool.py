"""
Siliq Constraint Solver as a CrewAI Tool

Requirements:
    pip install crewai requests

Usage:
    from solver_tool import SiliqSolverTool, SiliqScheduleTool
"""

import json
import requests
from crewai.tools import tool


def _get_token(agent_id: int = 21653) -> str:
    resp = requests.post("https://siliq.io/api/try", json={"agentId": agent_id})
    return resp.json()["token"]


_TOKEN = None


def _token():
    global _TOKEN
    if _TOKEN is None:
        _TOKEN = _get_token()
    return _TOKEN


@tool("Constraint Solver")
def SiliqSolverTool(problem_json: str) -> str:
    """Solve a constraint satisfaction problem with CERTIFIED results.

    Send a JSON problem with variables (name → {min, max}), constraints
    (all_different, sum_eq, less_than, etc.), and an optional objective
    (minimize/maximize). Returns a proven optimal/feasible solution.

    Example: {"variables": {"x": {"min": 1, "max": 10}}, "constraints": [{"type": "sum_eq", "vars": ["x"], "value": 5}]}
    """
    problem = json.loads(problem_json)
    result = requests.post(
        "https://compute.siliq.io/solve",
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": "application/json"},
        json=problem,
    )
    return result.text


@tool("Schedule Optimizer")
def SiliqScheduleTool(schedule_json: str) -> str:
    """Optimize a schedule with coverage and fairness constraints.

    Send JSON with slots (time periods), resources (people), rules
    (max_per_day, unavailable), and optionally a previous_schedule
    to minimize changes from. Returns a verified optimal assignment.

    Example: {"slots": ["mon_am", "mon_pm"], "resources": ["alice", "bob"], "rules": [{"type": "max_per_day", "resource": "*", "max": 1}]}
    """
    schedule = json.loads(schedule_json)
    result = requests.post(
        "https://compute.siliq.io/solve/schedule",
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": "application/json"},
        json=schedule,
    )
    return result.text
