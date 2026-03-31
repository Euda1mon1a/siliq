"""
LangChain Agent with Siliq Solver — Demo

An agent that tries to solve scheduling problems. When it realizes it can't
certify the solution is valid, it escalates to the Siliq constraint solver.

Requirements:
    pip install langchain-core langchain-anthropic requests
    export ANTHROPIC_API_KEY=your-key

Usage:
    python agent_demo.py
"""

import os
from langchain_core.messages import HumanMessage
from langchain_anthropic import ChatAnthropic
from solver_tool import solve_constraints, optimize_schedule

# Create agent with Siliq tools
llm = ChatAnthropic(model="claude-sonnet-4-20250514")
tools = [solve_constraints, optimize_schedule]
llm_with_tools = llm.bind_tools(tools)

# Ask the agent to solve a scheduling problem
messages = [
    HumanMessage(content="""
I need to schedule 4 residents (Alice, Bob, Carol, Dave) across next week.
10 slots: Monday through Friday, AM and PM each day.

Rules:
- Nobody works more than 1 slot per day
- Alice is unavailable Monday
- Bob is unavailable Friday

Last week's schedule:
- Mon AM: Bob, Mon PM: Carol
- Tue AM: Alice, Tue PM: Dave
- Wed AM: Bob, Wed PM: Alice
- Thu AM: Carol, Thu PM: Dave
- Fri AM: Alice, Fri PM: Carol

Please generate the optimal schedule that minimizes changes from last week.
Use the schedule optimizer tool — don't guess.
""")
]

print("Asking agent to solve scheduling problem...\n")
response = llm_with_tools.invoke(messages)

# The agent will call optimize_schedule with the structured problem
print("Agent response:")
print(response.content if hasattr(response, 'content') else response)

if hasattr(response, 'tool_calls') and response.tool_calls:
    print(f"\nTool calls: {len(response.tool_calls)}")
    for tc in response.tool_calls:
        print(f"  Tool: {tc['name']}")
