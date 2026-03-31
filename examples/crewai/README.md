# CrewAI Integration

Use Siliq's constraint solver as a CrewAI Tool.

## Setup

```bash
pip install crewai requests
```

## solver_tool.py

```python
from solver_tool import SiliqSolverTool, SiliqScheduleTool

agent = Agent(
    role="Scheduler",
    tools=[SiliqScheduleTool],
    ...
)
```

## scheduling_crew.py

Full crew demo with three agents: analyst, solver operator, and reviewer. The solver agent calls Siliq for a certified optimal schedule.

```bash
export OPENAI_API_KEY=your-key
python scheduling_crew.py
```
