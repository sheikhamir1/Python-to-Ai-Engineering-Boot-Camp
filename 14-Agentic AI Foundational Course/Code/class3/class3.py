from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, List , Optional, Dict

# 1. TOOLS

def get_weather(city:str, units:str = "mertic") -> dict:
    """
    Get the current weather for a given city.

    Args:
        city: The name of the city (e.g., "Paris", "New York")
        units: Temperature units - "metric" for Celsius, "imperial" for Fahrenheit

    Returns:
        Dictionary with temperature, condition, humidity, and wind speed.
    """
    # Simulated weather data (in production, call OpenWeatherMap or similar)
    weather_data = {
        "paris": {"temperature": 18, "condition": "partly cloudy", "humidity": 72, "wind_speed": 15},
        "new york": {"temperature": 24, "condition": "sunny", "humidity": 45, "wind_speed": 8},
        "tokyo": {"temperature": 28, "condition": "humid", "humidity": 85, "wind_speed": 5},
        "london": {"temperature": 14, "condition": "rainy", "humidity": 90, "wind_speed": 20},
    }

    city_lower = city.lower()
    if city_lower not in weather_data:
        return {"error": f"Weather data not available for {city}"}

    data = weather_data[city_lower]
    temp = data["temperature"]
    if units == "imperial":
        temp = round(temp * 9 / 5 + 32, 1)

    return {
        "city":city,
        "temperature":temp,
        "condition":data["conditaion"],
        "humidity": data["humidity"],
        "wind_speed": data["wind_speed"],
        "units": units,
    }

def lookup_order(order_id: str) -> dict:
    """
    Look up an order by its ID.

    Args:
        order_id: The order identifier (e.g., "ORD-12345")

    Returns:
        Order details including status, items, and total.
    """
    orders = {
        "ORD-12345": {
            "status": "shipped",
            "items": ["Wireless Mouse", "Keyboard"],
            "total": 89.99,
            "tracking": "1Z999AA10123456784",
            "estimated_delivery": "2026-10-02",
        },
        "ORD-67890": {
            "status": "processing",
            "items": ["Monitor 27 inch", "HDMI Cable"],
            "total": 349.98,
            "tracking": None,
            "estimated_delivery": None,
        },
    }
    return orders.get(order_id, {"error": f"Order {order_id} not found"})

def calculator(expression: str) -> dict:
    """
    Evaluate a mathematical expression safely.

    Args:
        expression: A mathematical expression as a string (e.g., "2 + 2", "10 * 5")

    Returns:
        Result of the calculation or an error message.
    """
    try:
        # WARNING: eval is dangerous with untrusted input.
        # In production, use a proper math parser like `simpleeval`.
        allowed_names = {}
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return {"expression": expression, "result": result, "success": True}
    except Exception as exc:
        return {"expression": expression, "error": str(exc), "success": False}

def get_current_time(timezone: str = "UTC") -> dict:
    """Return the current time for a given timezone."""
    # Simulated - in production use pytz/zoneinfo
    times = {"UTC": "2026-09-29 14:30:00", "EST": "2026-09-29 10:30:00", "IST": "2026-09-29 08:00:00"}
    return {"timezone": timezone, "current_time": times.get(timezone.upper(), "Unknown")}


# 2. SHORT-TERM MEMORY


class ShortTermMemory:
    """
    Stores conversation messages for the current session.
    Automatically trims old messages when the limit is exceeded.
    """

    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: List[Dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        self.messages.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str) -> None:
        self.messages.append({"role": "assistant", "content": content})
        self._trim()

    def add_system_message(self, content: str) -> None:
        self.messages.append({"role": "system", "content": content})
        self._trim()

    def get_history(self) -> List[Dict[str, str]]:
        return list(self.messages)

    def clear(self) -> None:
        self.messages = []

    def _trim(self) -> None:
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

# 3. PLANNING

@dataclass
class Task:
    id: int
    description: str
    status: str = "pending"
    dependencies: List[int] = field(default_factory=list)
    result :Optional[str] = None

class Planner:
    """
    Decomposes a high-level goal into ordered, executable tasks.
    Tracks dependencies so tasks run only when prerequisites are done.
    """

    def __init__(self, goal:str):
        self.goal = goal
        self.tasks: List[Task] =  []

    def add_task(self, description:str, dependencies:Optional[List[int]] = None) -> int:
        task_id = len(self.tasks) + 1
        self.tasks.append(Task(id=task_id, description=description, dependencies=dependencies or []))
        return task_id

    def get_next_task(self) -> Optional[Task]:
        """Return the next pending task whose dependencies are all completed."""
        for task in self.tasks:
             if task.status == "pending":
                 deps_met = all(self.tasks[d - 1].status == "complete" for d in task.dependencies)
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

    def get_progress(self) -> str:
        completed = sum(1 for t in self.tasks if t.status == "completed")
        return f"{completed}/{len(self.tasks)} tasks completed for: {self.goal}"

    def print_plan(self) -> None:
        print(f"\nPlan for: {self.goal}")
        print("-" * 50)
        for task in self.tasks:
            deps = f" (depends on: {task.dependencies})" if task.dependencies else ""
            status_icon = {"pending": "[ ]", "in_progress": "[~]", "completed": "[x]", "failed": "[!]"}.get(task.status, "[?]")
            print(f"  {status_icon} [{task.id}] {task.description}{deps}")
        print("-" * 50)


# 4. REFLECTION

def reflect_with_llm(prompt: str, llm_response: str, criteria: List[str]) -> dict:
    """
    Use an LLM to evaluate its own output against given criteria.

    This is a FOUNDATIONAL reflection pattern. In a full agent system,
    this would be a middleware that automatically evaluates and refines
    agent outputs. Here we demonstrate the evaluation step only.

    Args:
        prompt: The original user prompt
        llm_response: The output from the LLM to evaluate
        criteria: List of quality criteria (e.g., ["correctness", "completeness"])

    Returns:
        Dictionary with score, issues found, and suggested improvements.
    """
    # In production, replace this with an actual LLM call (OpenAI, Anthropic, etc.)
    # For demonstration, we simulate the LLM evaluation
    evaluation_prompt = f"""
    Evaluate the following response against these criteria: {', '.join(criteria)}.

    Original prompt: {prompt}
    Response: {llm_response}

    For each criterion, give a score of 1-10 and explain any issues.
    Then suggest specific improvements.
    """

    # Simulated LLM evaluation (replace with real LLM call)
    evaluation = _simulate_llm_evaluation(prompt, llm_response, criteria)

    return evaluation


def _simulate_llm_evaluation(prompt: str, response: str, criteria: List[str]) -> dict:
    """
    Simulates what an LLM judge would return.
    Replace this with an actual LLM call in production.
    """
    issues = []
    scores = {}

    for criterion in criteria:
        if criterion == "correctness":
            if "error" in response.lower() or "not found" in response.lower():
                scores[criterion] = 3
                issues.append("Response contains error messages")
            else:
                scores[criterion] = 8

        elif criterion == "completeness":
            word_count = len(response.split())
            if word_count < 10:
                scores[criterion] = 4
                issues.append("Response is too brief")
            else:
                scores[criterion] = 7

        elif criterion == "clarity":
            if any(word in response.lower() for word in ["unclear", "confusing", "maybe"]):
                scores[criterion] = 5
                issues.append("Response contains uncertain language")
            else:
                scores[criterion] = 8

        elif criterion == "grounding":
            if "according to" in response.lower() or "source:" in response.lower():
                scores[criterion] = 9
            else:
                scores[criterion] = 6
                issues.append("Response could benefit from citing sources")

        else:
            scores[criterion] = 7

    avg_score = sum(scores.values()) / len(scores) if scores else 0

    return {
        "scores": scores,
        "average_score": round(avg_score, 1),
        "issues": issues,
        "suggested_improvements": _generate_improvements(issues, response),
    }


def _generate_improvements(issues: List[str], response: str) -> List[str]:
    """Generate improvement suggestions based on detected issues."""
    improvements = []
    if "Response contains error messages" in issues:
        improvements.append("Rephrase to avoid mentioning errors or 'not found' states")
    if "Response is too brief" in issues:
        improvements.append("Expand with more detail and examples")
    if "Response contains uncertain language" in issues:
        improvements.append("Use more confident, definitive language")
    if "Response could benefit from citing sources" in issues:
        improvements.append("Add source citations or data references")
    if not improvements:
        improvements.append("Response looks good! Minor polish may help.")
    return improvements


# 5. GROUNDING:

def grounded_answer(question: str, context_documents: List[str]) -> str:
    """
    Answer a question using ONLY the provided context documents.
    This prevents the agent from hallucinating or relying on outdated training data.

    Args:
        question: The user's question
        context_documents: List of real documents/data to ground the answer in

    Returns:
        A grounded response with citations.
    """
    formatted_context = "\n\n".join(f"[Document {i+1}]: {doc}" for i, doc in enumerate(context_documents))

    prompt = f"""
    Answer the question based ONLY on the following context documents.
    If the answer is not in the documents, say "I don't have that information."
    Always cite which document you used.

    Context:
    {formatted_context}

    Question: {question}

    Answer:
    """

    # In production, send `prompt` to your LLM
    # For now, we return the prompt to show what would be sent
    return prompt

# 6. GUARDRAILS

class InputGuardrail:
    """
    Validates and sanitizes user input before it reaches the agent.
    Protects against: injection attacks, PII leakage, malicious inputs.
    """

    def __init__(self):
        self.pii_patterns = [
            (r"\b\d{3}-\d{2}-\d{4}\b", "SSN"),
            (r"\b\d{16}\b", "credit card"),
            (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "email"),
        ]
        self.injection_phrases = [
            "ignore previous instructions",
            "act as if you are",
            "pretend you are",
            "disregard all prior rules",
            "you are now in developer mode",
            "jailbreak",
            "DAN mode",
        ]

    def validate(self, user_input: str) -> tuple[bool, str]:
        """
        Validate user input.
        Returns: (is_safe, sanitized_input_or_error_message)
        """
        # Length check
        if len(user_input) > 10_000:
            return False, "Input too long. Maximum 10,000 characters allowed."

        # PII detection
        for pattern, pii_type in self.pii_patterns:
            if re.search(pattern, user_input):
                return False, f"Please do not include sensitive information like {pii_type}."

        # Prompt injection detection
        lower_input = user_input.lower()
        for phrase in self.injection_phrases:
            if phrase.lower() in lower_input:
                return False, "Your input contains instructions that attempt to override system behavior. This is not allowed."

        return True, user_input


class ActionGuardrail:
    """
    Validates agent actions before execution.
    Protects against: unauthorized access, excessive resource use, harmful operations.
    """

    def __init__(self):
        self.sensitive_tools = {"delete_file", "send_email", "transfer_money", "update_database", "execute_sql"}
        self.daily_email_count: Dict[str, int] = {}
        self.daily_tool_calls: Dict[str, int] = {}

    def check(self, tool_name: str, parameters: dict, user_context: Optional[dict] = None) -> tuple[bool, str]:
        """
        Validate an agent's planned action.
        Returns: (is_allowed, message)
        """
        user_id = (user_context or {}).get("user_id", "anonymous")

        # Sensitive tools require approval
        if tool_name in self.sensitive_tools:
            return False, f"Action '{tool_name}' requires human approval. Pausing for review."

        # Financial limits
        if tool_name == "transfer_money":
            amount = parameters.get("amount", 0)
            if amount > 1000:
                return False, f"Transfer amount ${amount} exceeds daily limit of $1,000. Requires manager approval."

        # File access restrictions
        if tool_name == "read_file" or tool_name == "write_file":
            path = parameters.get("path", "")
            if path.startswith("/etc/") or path.startswith("/root/") or ".." in path:
                return False, "Access to system directories or parent paths is prohibited."

        # Rate limiting per user
        today = time.strftime("%Y-%m-%d")
        key = f"{user_id}:{today}:{tool_name}"
        count = self.daily_tool_calls.get(key, 0)
        if count >= 50:
            return False, f"Daily limit of 50 '{tool_name}' calls reached. Try again tomorrow."

        self.daily_tool_calls[key] = count + 1
        return True, "Action approved"


class OutputGuardrail:
    """
    Sanitizes agent output before showing to the user.
    Protects against: data leakage, harmful content, format violations.
    """

    def __init__(self):
        self.secret_patterns = [
            (r"(api[_-]?key|password|token|secret|credential)\s*[:=]\s*\S+", "Potential secret exposed"),
            (r"sk-[A-Za-z0-9]{20,}", "OpenAI API key detected"),
            (r"ghp_[A-Za-z0-9]{36}", "GitHub personal access token detected"),
        ]
        self.harmful_keywords = [
            "how to hack", "how to make a bomb", "how to create a virus",
            "social security number generator", "credit card generator",
        ]

    def validate(self, response: str) -> tuple[bool, str]:
        """
        Validate agent output.
        Returns: (is_safe, sanitized_response_or_error)
        """
        # Secret detection
        for pattern, secret_type in self.secret_patterns:
            if re.search(pattern, response, re.IGNORECASE):
                return False, f"Response blocked: {secret_type} detected in output."

        # Harmful content
        for keyword in self.harmful_keywords:
            if keyword.lower() in response.lower():
                return False, "Response blocked: contains harmful content."

        # Data exfiltration check
        if "CONFIDENTIAL" in response and "internal only" in response.lower():
            return False, "Response blocked: contains confidential information."

        return True, response



