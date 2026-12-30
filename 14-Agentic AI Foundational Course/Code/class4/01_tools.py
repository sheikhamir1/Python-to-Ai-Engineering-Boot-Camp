# """
# 01_tools.py -- Tools: External Capabilities Agents Can Call
# =========================================================

# What you will learn:
#   - What a "tool" actually is in agent systems
#   - How the LLM "calls" a tool (it doesn't - the agent runtime does)
#   - How LangChain/LangGraph wrap tools as JSON schemas
#   - A working demo: LLM decides when to call a tool, agent executes it

# Key distinction:
#   - LLM = the model that REASONs and GENERATES text
#   - Tool = a Python function the agent can CALL
#   - Agent = the LOOP that connects LLM + tools + memory + guardrails

# When people say "LLM calls a tool", they really mean:
#   The LLM outputs a structured "tool call" request, and the AGENT RUNTIME
#   (LangChain/LangGraph/our code) actually executes the function.
# """

from __future__ import annotations

import json
import os
import re
import time
from typing import Any , Dict , Optional

import ollama

# config
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA__HOST = os.getenv("OLLAMA__HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA__HOST)

# '''

# CLEAR EXPLANATION: LLM vs TOOL vs AGENT

# LLM (Large Language Model):
#   - A neural network trained to predict text
#   - It generates words/sentences
#   - It CANNOT execute code, access APIs, or affect the real world
#   - It only writes text

# Tool:
#   - A regular Python function
#   - It CAN execute code, access APIs, read files, etc.
#   - It has NO intelligence -- it just does what it's told

# Agent:
#   - The SYSTEM that connects the LLM and tools
#   - It: sends user input to LLM -> parses LLM output -> decides if a tool
#     was requested -> executes the tool -> sends result back to LLM -> repeats
#   - LangChain's AgentExecutor and LangGraph's agent runtime ARE agents

# So when the LLM "calls" a tool:
#   1. LLM writes: "I should call get_weather({'city': 'Paris'})"
#   2. AGENT (our code) parses that text
#   3. AGENT actually runs the Python function
#   4. AGENT feeds the result back to the LLM

# The LLM never touches the tool directly. It only generates text.
# '''

# TOOL 1
def get_weather(city: str, units: str = "metric") -> str:
    """
    Get current weather for a city.
    In production: calls OpenWeatherMap API.
    Here: returns demo data so the demo works without internet/API keys.
    """
    # Demo data -- simulates an API response
    demo_weather = {
        "paris": {"temp_c": 18, "condition": "partly cloudy", "humidity": 72, "wind_kmh": 15},
        "new york": {"temp_c": 24, "condition": "sunny", "humidity": 45, "wind_kmh": 8},
        "tokyo": {"temp_c": 28, "condition": "humid", "humidity": 85, "wind_kmh": 5},
        "london": {"temp_c": 14, "condition": "rainy", "humidity": 90, "wind_kmh": 20},
        "dubai": {"temp_c": 38, "condition": "hot and sunny", "humidity": 35, "wind_kmh": 10},
    }
    city_lower = city.lower()
    if city_lower not in demo_weather:
        return json.dumps({"error": f"No weather data for '{city}'. Try: Paris, New York, Tokyo, London, Dubai"})

    data = demo_weather[city_lower]
    if units == "imperial":
        data = dict(data)
        data["temp_f"] = round(data["temp_c"] * 9 / 5 + 32, 1)
        data.pop("temp_c", None)

    return json.dumps({"city": city, "units": units, **data})


# TOOL 2
def calculator(expression: str) -> str:
    """Evaluate a math expression. Safe eval with no builtins."""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return json.dumps({"expression": expression, "result": result, "success": True})
    except Exception as exc:
        return json.dumps({"expression": expression, "error": str(exc), "success": False})


# TOOL 3
ORDERS_DB = {
    "ORD-1001": {"status": "shipped", "items": ["Wireless Mouse", "Keyboard"], "total_usd": 89.99, "tracking": "1Z999AA10123456784", "eta": "2026-10-02"},
    "ORD-1002": {"status": "processing", "items": ["Monitor 27 inch", "HDMI Cable"], "total_usd": 349.98, "tracking": None, "eta": None},
    "ORD-1003": {"status": "delivered", "items": ["USB-C Hub"], "total_usd": 45.00, "tracking": "1Z888BB99887766554", "eta": "2026-09-25"},
}

def lookup_order(order_id: str) -> str:
    """Look up an order by ID. Demo data -- no real database needed."""
    result = ORDERS_DB.get(order_id.upper(), {"error": f"Order '{order_id}' not found. Try: ORD-1001, ORD-1002, ORD-1003"})
    return json.dumps(result)


# TOOL 4
from datetime import datetime, timezone, timedelta
TIMEZONES = {
    "UTC": timezone.utc,
    "EST": timezone(timedelta(hours=-5)),
    "IST": timezone(timedelta(hours=5, minutes=30)),
    "JST": timezone(timedelta(hours=9)),
    "PST": timezone(timedelta(hours=-8)),
}

def get_current_time(timezone_name: str = "UTC") -> str:
    """Get current time in a timezone. Uses real system time."""
    tz = TIMEZONES.get(timezone_name.upper(), timezone.utc)
    now = datetime.now(tz)
    return json.dumps({"timezone": timezone_name, "current_time": now.strftime("%Y-%m-%d %H:%M:%S %Z")})


# ---------------------------------------------------------------
# TOOL REGISTRY -- exactly what LangChain builds for you
# ---------------------------------------------------------------
# LangChain converts each tool into a JSON Schema and sends it to the
# LLM in the system prompt.  The LLM then knows:
#   - What tools exist
#   - What each tool does
#   - What parameters each tool needs
# Then, when the LLM decides to call a tool, it outputs a structured
# request that our agent runtime parses and executes.


TOOL_REGISTRY: Dict[str, Dict[str, Any]] = {
    "get_weather": {
        "func": get_weather,
        "description": "Get current weather for a city. Use when user asks about weather, temperature, or conditions.",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, e.g. 'Paris', 'New York', 'Tokyo'"},
                "units": {"type": "string", "description": "Temperature units: 'metric' or 'imperial'", "default": "metric"},
            },
            "required": ["city"],
        },
    },
    "calculator": {
        "func": calculator,
        "description": "Evaluate a mathematical expression. Use for any calculation.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "Math expression, e.g. '15 * 8 + 3', '200 * 0.15'"},
            },
            "required": ["expression"],
        },
    },
    "lookup_order": {
        "func": lookup_order,
        "description": "Look up order details by order ID. Use when user asks about orders, tracking, or purchases.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "Order ID, e.g. 'ORD-1001', 'ORD-1002'"},
            },
            "required": ["order_id"],
        },
    },
    "get_current_time": {
        "func": get_current_time,
        "description": "Get the current date and time in a timezone. Use when user asks about time or date.",
        "parameters": {
            "type": "object",
            "properties": {
                "timezone_name": {"type": "string", "description": "Timezone: UTC, EST, IST, JST, PST", "default": "UTC"},
            },
            "required": [],
        },
    },
}

def build_tool_schemas_for_llm() -> list:
    schemas = []
    for name, info in TOOL_REGISTRY.items():
        schemas.append(
            {
                "type":"function",
                "function" : {
                    "name" : name,
                    "description": info["description"],
                    "parameters": info["parameters"]
                }
            }
        )
    return schemas

# print(build_tool_schemas_for_llm())


# ---------------------------------------------------------------
# AGENT RUNTIME -- the loop that connects LLM + tools
# ---------------------------------------------------------------
SYSTEM_PROMPT = """You are a helpful assistant with access to tools.

You have access to the following tools:
{tool_descriptions}

HOW TO USE TOOLS:
When you need to call a tool, output ONLY this format (no extra text):
  TOOL_CALL: tool_name({{"param": "value"}})

Examples:
  TOOL_CALL: get_weather({{"city": "Paris"}})
  TOOL_CALL: calculator({{"expression": "15 * 8 + 3"}})
  TOOL_CALL: lookup_order({{"order_id": "ORD-1001"}})

After a tool returns a result, you will see:
  OBSERVATION: <result>

Then you can:
  - Call another tool if needed
  - Give your final answer with: FINAL ANSWER: <your answer>

RULES:
- Only call tools when you need external data
- If you don't know something, say so
- Do NOT make up data
"""


def parse_tool_call(model_output: str) -> Optional[Dict[str, Any]]:
    """
    Parse the LLM output to find a tool call.
    LangChain/LangGraph use JSON mode or function calling; we use regex
    to keep it transparent for learning.
    """
    match = re.search(r"TOOL_CALL:\s*(\w+)\s*\(\s*(.+?)\s*\)", model_output, re.DOTALL)
    if not match:
        return None
    tool_name = match.group(1)
    args_str = match.group(2)
    try:
        arguments = json.loads(args_str)
        return {"tool": tool_name, "arguments": arguments}
    except json.JSONDecodeError:
        return None


def execute_tool(tool_name: str, arguments: Dict[str, Any]) -> str:
    """
    This is the agent runtime executing the tool.
    LangChain/LangGraph do exactly this: parse -> look up -> call -> return.
    """
    if tool_name not in TOOL_REGISTRY:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    func = TOOL_REGISTRY[tool_name]["func"]
    try:
        result = func(**arguments)
        return result
    except Exception as exc:
        return json.dumps({"error": f"Tool execution failed: {exc}"})


def run_agent_with_tools(user_message: str, max_rounds: int = 5, model: str = None) -> str:
    """
    The complete agent loop using tools.
    This mirrors LangChain's AgentExecutor and LangGraph's agent runtime.
    """
    if model is None:
        model = OLLAMA_MODEL

    tool_descriptions = "\n".join(
        f"- {name}: {info['description']}" for name, info in TOOL_REGISTRY.items()
    )
    prompt = SYSTEM_PROMPT.format(tool_descriptions=tool_descriptions)
    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": user_message},
    ]

    print(f"\n{'='*70}")
    print(f"USER: {user_message}")
    print(f"{'='*70}")
    print("\n[STEP 1] Agent sends user message + tool list to LLM")
    print("  The LLM now knows:")
    print("    - What the user wants")
    print("    - What tools are available")
    print("    - How to call a tool (TOOL_CALL: tool_name({...}))")
    print("  LLM is thinking...")

    tool_used_in_previous_round = False

    for round_num in range(max_rounds):
        # --- LLM generates text (it THINKS and decides whether to call a tool) ---
        response = client.chat(model=model, messages=messages, options={"temperature": 0.1})
        model_output = response["message"]["content"].strip()

        # --- Check if the LLM decided to use a tool ---
        tool_call = parse_tool_call(model_output)

        if tool_call:
            tool_used_in_previous_round = True
            tool_name = tool_call["tool"]
            arguments = tool_call["arguments"]

            print(f"\n[STEP 2] LLM DECISION: Use tool -> YES")
            print(f"  LLM output: TOOL_CALL: {tool_name}({arguments})")
            print(f"  Why? The LLM realized it doesn't have the answer in its training data")
            print(f"       and chose '{tool_name}' because the user's question matches")
            print(f"       this tool's description.")

            print(f"\n[STEP 3] Agent parses the LLM output")
            print(f"  Agent extracts: tool_name='{tool_name}', arguments={arguments}")
            print(f"  This is just regex/text parsing -- the LLM doesn't execute code.")

            print(f"\n[STEP 4] Agent executes the tool (REAL Python function runs here)")
            if tool_name not in TOOL_REGISTRY:
                observation = json.dumps({"error": f"Unknown tool: {tool_name}"})
                print(f"  ERROR: Tool '{tool_name}' not found in registry.")
            else:
                func = TOOL_REGISTRY[tool_name]["func"]
                start = time.time()
                result = func(**arguments)
                elapsed = time.time() - start
                observation = result
                print(f"  Agent calls: {tool_name}({arguments})")
                print(f"  Tool returned: {observation[:500]}{'...' if len(observation) > 500 else ''}")
                print(f"  (execution time: {elapsed:.3f}s)")

            print(f"\n[STEP 5] Agent feeds tool result back to LLM")
            print(f"  Agent appends to conversation history:")
            print(f"    - assistant: {model_output[:500]}...")
            print(f"    - user: OBSERVATION ({tool_name}): {observation[:100]}...")
            print(f"  The LLM will see this data in the next round.")

            messages.append({"role": "assistant", "content": model_output})
            messages.append({"role": "user", "content": f"OBSERVATION ({tool_name}): {observation}\n\nContinue. If you have the answer, respond with: FINAL ANSWER: <answer>"})
            continue

        # --- LLM decided NOT to use a tool ---
        if tool_used_in_previous_round:
            print(f"\n[STEP 2] LLM DECISION: Use tool -> NO (no more tools needed)")
            print(f"  The LLM already received the tool result in the previous round.")
            print(f"  Now it generates the final answer from that data.")
        else:
            print(f"\n[STEP 2] LLM DECISION: Use tool -> NO")
            print(f"  The LLM believes it can answer directly from its training knowledge.")
            print(f"  No tool call was detected in the output.")

        # Check for final answer marker
        if "FINAL ANSWER:" in model_output:
            final = model_output.split("FINAL ANSWER:", 1)[1].strip()
            print(f"\n[STEP 3] LLM gives final answer")
            if tool_used_in_previous_round:
                print(f"  LLM reads the tool result from conversation history")
                print(f"  and converts it into natural language.")
                print(f"  LLM output: {final}")
            else:
                print(f"  LLM output: FINAL ANSWER: {final}")
            print(f"\n[RESULT] {final}")
            return final

        # No tool, no final answer -- treat as final
        print(f"\n[STEP 3] LLM gives final answer")
        if tool_used_in_previous_round:
            print(f"  LLM reads the tool result from conversation history")
            print(f"  and converts it into natural language.")
        else:
            print(f"  LLM answers directly from training knowledge.")
        print(f"  LLM output: {model_output}")
        print(f"\n[RESULT] {model_output}")
        return model_output

    return "Max rounds reached without final answer."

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
        print(f"Cannot connect to Ollama at {OLLAMA__HOST}: {exc}")
        print("Make sure Ollama Desktop is running.")
        return False, "", []


def main() -> None:
    print("\n" + "=" * 70)
    print("  01_tools.py -- How LLMs Use Tools (From Scratch)")
    print("=" * 70)

    print("\nAvailable tools:")
    for name, info in TOOL_REGISTRY.items():
        print(f"  - {name}: {info['description']}")
        print(f"    Parameters: {list(info['parameters']['properties'].keys())}")

    # Check Ollama and get available models
    is_running, detected_model, available_models = check_ollama()

    if not is_running:
        print("\n[Ollama not available -- showing tool calls only]")
        print("To run the LLM demo:")
        print("  1. Make sure Ollama Desktop is running")
        print(f"  2. Models are stored in: D:\\Coding\\Ollama Models")
        print("  3. Pull a model if needed: ollama pull llama3.1:8b")
        return

    print(f"\n[Ollama connected] Using model: {detected_model}")
    if detected_model != OLLAMA_MODEL:
        print(f"  (Note: '{OLLAMA_MODEL}' not found, using '{detected_model}' instead)")

    # --- DEMO 1: LLM calls weather tool ---
    print("\n" + "-" * 70)
    print("DEMO 1: LLM uses weather tool")
    print("-" * 70)
    run_agent_with_tools("What is the weather in Paris?", model=detected_model)

    # --- DEMO 2: LLM calls calculator tool ---
    print("\n" + "-" * 70)
    print("DEMO 2: LLM uses calculator tool")
    print("-" * 70)
    run_agent_with_tools("Calculate 15% of 200, then add 50 to the result", model=detected_model)

    # --- DEMO 3: LLM calls multiple tools in sequence ---
    print("\n" + "-" * 70)
    print("DEMO 3: LLM uses multiple tools")
    print("-" * 70)
    run_agent_with_tools("What's the weather in Tokyo and what time is it there right now?", model=detected_model)

    # --- DEMO 4: LLM calls order lookup tool ---
    print("\n" + "-" * 70)
    print("DEMO 4: LLM uses order lookup tool")
    print("-" * 70)
    run_agent_with_tools("Can you check the status of my order ORD-1001?", model=detected_model)

    # --- DEMO 5: LLM decides NOT to use a tool ---
    print("\n" + "-" * 70)
    print("DEMO 5: LLM answers without tools (uses only training knowledge)")
    print("-" * 70)
    run_agent_with_tools("hi how are you what is you name", model=detected_model)
    print("try new web search")
    run_agent_with_tools("tell me the current news by searching the web", model=detected_model)

    # print("\n" + "=" * 70)
    # print("Key Takeaway:")
    # print("  - The LLM GENERATES the decision to call a tool")
    # print("  - The AGENT (our code) EXECUTES the actual function")
    # print("  - LangChain/LangGraph automate this loop for you")
    # print("=" * 70)

if __name__ == "__main__":
    main()

    