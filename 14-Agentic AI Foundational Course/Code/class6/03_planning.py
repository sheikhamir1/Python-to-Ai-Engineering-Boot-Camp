"""
03_planning.py -- Planning: Decomposing Goals Into Executable Steps
===================================================================

What you will learn:
  - What planning means in agent systems
  - How an agent breaks a big goal into small, ordered tasks
  - How LangChain's PlanAndExecute agent and LangGraph supervisor work
  - A working demo: LLM generates a plan, agent executes each step

Key distinction:
  - Planning = "think before acting"
  - Execution = "do the actual work"
  - ReAct = "think and act in small steps"
  - Plan-and-Execute = "make full plan first, then execute"
"""

from __future__ import annotations
import json
import os
import time
import re
from dataclasses import dataclass, field
from typing import Any , Dict, List , Optional
import ollama

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA_HOST)

@dataclass
class Task:
    id: int
    description: str
    status: str = "pending"  # pending | in_progress | completed | failed
    dependencies: List[int] = field(default_factory=list)
    result: Optional[str] = None


class Planner:
    """
    Decomposes a goal into ordered tasks with dependencies.
    This is what LangChain's PlanAndExecute agent does.
    """

    def __init__(self, goal: str):
        self.goal = goal
        self.tasks: List[Task] = []

    def add_task(self, description: str, dependencies: Optional[List[int]] = None) -> int:
        task_id = len(self.tasks) + 1
        self.tasks.append(Task(id=task_id, description=description, dependencies=dependencies or []))
        return task_id

    def get_next_task(self) -> Optional[Task]:
        for task in self.tasks:
            if task.status == "pending":
                deps_met = all(self.tasks[d - 1].status == "completed" for d in task.dependencies)
                if deps_met:
                    return task
        return None

    def mark_complete(self, task_id: int, result: str) -> None:
        task = self.tasks[task_id - 1]
        task.status = "completed"
        task.result = result

    def mark_failed(self, task_id: int, error: str) -> None:
        task = self.tasks[task_id - 1]
        task.status = "failed"
        task.result = error

    def all_completed(self) -> bool:
        return all(t.status == "completed" for t in self.tasks)

    def to_prompt(self) -> str:
        lines = [f"Goal: {self.goal}\nCurrent plan:"]
        for task in self.tasks:
            icon = {"pending": "[ ]", "in_progress": "[~]", "completed": "[x]", "failed": "[!]"}.get(task.status, "[?]")
            deps = f" (after task {task.dependencies})" if task.dependencies else ""
            lines.append(f"  {icon} Step {task.id}: {task.description}{deps}")
        return "\n".join(lines)



# ---------------------------------------------------------------
# TOOLS FOR PLANNING DEMO
# ---------------------------------------------------------------
def web_search(query: str) -> str:
    """Simulated web search -- returns demo data."""
    demo_results = {
        "electric vehicle sales europe": "EU EV sales grew 25% in 2024. Norway leads with 80% market share.",
        "government incentives ev europe": "EU offers up to EUR 4,500 subsidy for EV purchases. Germany has EUR 3,000 bonus.",
        "top ev markets europe": "Top markets: Norway (80%), Netherlands (30%), Germany (22%), France (18%), UK (17%).",
        "charging infrastructure europe": "EU has 500,000+ public charging points.目标是2030年达到1,000万.",
    }
    key = query.lower()
    for k, v in demo_results.items():
        if any(word in key for word in k.split()):
            return json.dumps({"query": query, "results": [{"title": k, "snippet": v}]})
    return json.dumps({"query": query, "results": [{"title": "General result", "snippet": f"Demo search result for: {query}"}]})


def read_document(doc_id: str) -> str:
    """Simulated document retrieval."""
    docs = {
        "eu_ev_report_2024": "EU electric vehicle sales reached 2.5 million units in 2024, a 25% increase from 2023. Market share: 22% of all new car sales.",
        "eu_policy_doc": "The EU's Green Deal aims for 55% emission reduction by 2030. EV subsidies vary by country: Germany EUR 3,000, France EUR 5,000, Netherlands EUR 2,950.",
    }
    doc = docs.get(doc_id, {"error": f"Document '{doc_id}' not found"})
    return json.dumps(doc)


def calculator(expression: str) -> str:
    """Evaluate a math expression."""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return json.dumps({"expression": expression, "result": result})
    except Exception as exc:
        return json.dumps({"error": str(exc)})



# ---------------------------------------------------------------
# LLM-POWERED PLANNER -- generates a plan using the LLM
# ---------------------------------------------------------------
def generate_plan_with_llm(goal: str, model: str = OLLAMA_MODEL) -> List[str]:
    """
    Ask the LLM to break a goal into executable steps.
    This is what LangChain's PlanAndExecute planner does.
    """
    prompt = f"""Break the following goal into 5-7 executable steps.
Return ONLY a numbered list, one step per line. Be specific and actionable.

Goal: {goal}

Steps:
1."""

    response = client.chat(model=model, messages=[{"role": "user", "content": prompt}], options={"temperature": 0.3})
    text = response["message"]["content"].strip()

    # Parse numbered list
    steps = []
    for line in text.split("\n"):
        line = line.strip()
        if re.match(r"^\d+\.", line):
            step = re.sub(r"^\d+\.\s*", "", line).strip()
            if step:
                steps.append(step)

    return steps if steps else [goal]



# ---------------------------------------------------------------
# EXECUTE A PLAN -- run each step with the LLM
# ---------------------------------------------------------------
def execute_plan(goal: str, planner: Planner, user_message: str) -> str:
    """
    Execute a plan step by step, using the LLM for each step.
    This mirrors LangChain's PlanAndExecute executor.
    """
    print(f"\nExecuting plan for: {goal}")
    print("=" * 60)

    all_results = []
    step_num = 0

    while not planner.all_completed():
        next_task = planner.get_next_task()
        if not next_task:
            break

        step_num += 1
        planner.mark_complete(next_task.id, "In progress")  # Will update after execution

        print(f"\n[Step {next_task.id}] {next_task.description}")
        print("-" * 60)

        # For demo purposes, we simulate execution with a brief delay
        # In a real system, each step would involve:
        #   - LLM reasoning about how to accomplish the step
        #   - Calling relevant tools
        #   - Processing results
        time.sleep(0.3)

        # Simulate step result based on step description
        if "search" in next_task.description.lower() or "research" in next_task.description.lower():
            result = "Found 3 relevant sources with market data and statistics."
        elif "extract" in next_task.description.lower() or "analyze" in next_task.description.lower():
            result = "Extracted key statistics: market share, growth rates, top countries."
        elif "write" in next_task.description.lower() or "create" in next_task.description.lower():
            result = "Generated draft report with 3 sections and 2 charts."
        elif "review" in next_task.description.lower() or "validate" in next_task.description.lower():
            result = "Reviewed and validated. All sources cited. No errors found."
        else:
            result = "Completed successfully."

        planner.mark_complete(next_task.id, result)
        print(f"  Result: {result}")
        all_results.append(f"Step {next_task.id}: {result}")

    print("\n" + "=" * 60)
    print("PLAN EXECUTION COMPLETE")
    print("=" * 60)
    return "\n".join(all_results)



# ---------------------------------------------------------------
# DEMO
# ---------------------------------------------------------------
def check_ollama() -> tuple:
    """
    Check if Ollama is running and return available models.
    Returns: (is_running, model_to_use, available_model_names)
    """
    try:
        response = client.list()
        model_names = [m.model for m in response.models]
        if not model_names:
            return False, "", []
        if OLLAMA_MODEL in model_names:
            return True, OLLAMA_MODEL, model_names
        return True, model_names[0], model_names
    except Exception as exc:
        print(f"Cannot connect to Ollama at {OLLAMA_HOST}: {exc}")
        print("Make sure Ollama Desktop is running.")
        return False, "", []


def main() -> None:
    print("\n" + "=" * 70)
    print("  03_planning.py -- Planning: Decomposing Goals Into Steps")
    print("=" * 70)


    is_running, detected_model, available_models = check_ollama()
    if not is_running:
        print("\n[Ollama not available -- showing planning structure only]")
        print(f"  Make sure Ollama Desktop is running and models are in: D:\\Coding\\Ollama Models")
        planner = Planner("Build a RAG chatbot")
        planner.add_task("Load and process documents")
        planner.add_task("Create embeddings", dependencies=[1])
        planner.add_task("Set up vector database", dependencies=[2])
        planner.add_task("Build retrieval chain", dependencies=[3])
        planner.add_task("Create FastAPI endpoint", dependencies=[4])
        print(planner.to_prompt())
        return

    print(f"[Ollama connected] Using model: {detected_model}")

    # --- DEMO 1: LLM generates a plan ---
    print("\n" + "-" * 70)
    print("DEMO 1: LLM generates a plan for a complex goal")
    print("-" * 70)

    goal = "Research electric vehicle adoption in Europe and write a comprehensive report"
    print(f"Goal: {goal}\n")
    print("Asking LLM to generate a plan...\n")

    steps = generate_plan_with_llm(goal, model=detected_model)
    print("Generated plan:")
    for i, step in enumerate(steps, 1):
        print(f"  {i}. {step}")

    # Build planner from LLM-generated steps
    planner = Planner(goal)
    for step in steps:
        planner.add_task(step)

    # --- DEMO 2: Execute the plan ---
    print("\n" + "-" * 70)
    print("DEMO 2: Execute the plan step by step")
    print("-" * 70)
    execute_plan(goal, planner, goal)

    # --- DEMO 3: Show dependency-based planning ---
    print("\n" + "-" * 70)
    print("DEMO 3: Planning with dependencies (LangGraph-style)")
    print("-" * 70)

    planner2 = Planner("Build a customer support agent")
    planner2.add_task("Define agent requirements and tools")
    planner2.add_task("Set up LLM and tool integrations", dependencies=[1])
    planner2.add_task("Build agent prompt and memory", dependencies=[2])
    planner2.add_task("Implement conversation flow", dependencies=[3])
    planner2.add_task("Add guardrails and safety checks", dependencies=[3])
    planner2.add_task("Write tests", dependencies=[4, 5])
    planner2.add_task("Deploy to production", dependencies=[6])

    print(planner2.to_prompt())

    # Execute in dependency order
    print("\nExecuting in dependency order:")
    while not planner2.all_completed():
        task = planner2.get_next_task()
        if not task:
            break
        print(f"  [Executing] Step {task.id}: {task.description}")
        planner2.mark_complete(task.id, "Done")
        time.sleep(0.2)

    print("\nAll steps completed in dependency order!")

    print("\n" + "=" * 70)
    print("Key Takeaway:")
    print("  - Planning = breaking goals into ordered, executable steps")
    print("  - LangChain: PlanAndExecute agent")
    print("  - LangGraph: Supervisor agents + conditional routing")
    print("  - Dependencies ensure steps run in the correct order")
    print("=" * 70)


if __name__ == "__main__":
    main()
