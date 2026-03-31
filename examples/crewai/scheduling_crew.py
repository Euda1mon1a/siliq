"""
CrewAI Scheduling Crew with Siliq Solver

A crew of agents that collaborates on schedule optimization:
1. Analyst agent gathers requirements
2. Solver agent calls Siliq for certified optimal schedule
3. Reviewer agent validates and presents results

Requirements:
    pip install crewai requests
    export OPENAI_API_KEY=your-key  # or ANTHROPIC_API_KEY

Usage:
    python scheduling_crew.py
"""

from crewai import Agent, Task, Crew
from solver_tool import SiliqSolverTool, SiliqScheduleTool

# Define agents
analyst = Agent(
    role="Schedule Analyst",
    goal="Understand scheduling requirements and translate them into constraint models",
    backstory="You are an expert at understanding complex scheduling requirements and converting them into structured constraint satisfaction problems.",
)

solver = Agent(
    role="Constraint Solver Operator",
    goal="Use the Siliq constraint solver to find certified optimal schedules",
    backstory="You operate the Siliq constraint solver. You take structured scheduling problems and call the solver API to get mathematically verified solutions. You never guess — you always use the tool.",
    tools=[SiliqScheduleTool],
)

reviewer = Agent(
    role="Schedule Reviewer",
    goal="Verify the generated schedule meets all stated requirements",
    backstory="You review optimized schedules to confirm they satisfy all constraints. You check for coverage gaps, fairness issues, and rule violations.",
)

# Define tasks
analyze = Task(
    description="""Analyze this scheduling request and prepare a structured problem:

    Schedule 4 residents (Alice, Bob, Carol, Dave) for next week.
    10 slots: Mon-Fri, AM and PM.
    Rules: max 1 slot per person per day. Alice off Monday. Bob off Friday.
    Minimize changes from last week: Mon AM=Bob, Mon PM=Carol, Tue AM=Alice,
    Tue PM=Dave, Wed AM=Bob, Wed PM=Alice, Thu AM=Carol, Thu PM=Dave,
    Fri AM=Alice, Fri PM=Carol.

    Output the structured JSON for the Schedule Optimizer tool.""",
    expected_output="A JSON object with slots, resources, rules, and previous_schedule",
    agent=analyst,
)

optimize = Task(
    description="Take the structured scheduling problem and call the Schedule Optimizer tool to get a certified optimal schedule. Return the full solver response.",
    expected_output="The solver's JSON response with status, schedule, and changes_from_previous",
    agent=solver,
)

review = Task(
    description="Review the optimized schedule. Verify: (1) every slot is covered, (2) nobody works >1 slot/day, (3) Alice is off Monday, (4) Bob is off Friday, (5) changes from last week are minimized. Present a clean summary.",
    expected_output="A formatted schedule table with verification notes",
    agent=reviewer,
)

# Run
crew = Crew(
    agents=[analyst, solver, reviewer],
    tasks=[analyze, optimize, review],
    verbose=True,
)

print("Starting scheduling crew...\n")
result = crew.kickoff()
print("\n" + "=" * 60)
print("FINAL RESULT:")
print("=" * 60)
print(result)
