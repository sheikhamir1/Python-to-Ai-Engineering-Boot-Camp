# Agentic AI Building Blocks & Reasoning Patterns

> **Purpose**: Understand the foundational concepts that make AI agents capable, and the reasoning patterns that power their decision-making.

---

## Table of Contents

1. [Foundational Agent Concepts](#1-foundational-agent-concepts)
   - 1.1 [Tools: External Capabilities Agents Can Call](#11-tools-external-capabilities-agents-can-call)
   - 1.2 [Memory: Short-term vs Long-term](#12-memory-short-term-vs-long-term)
   - 1.3 [Planning: Decomposing Goals Into Executable Steps](#13-planning-decomposing-goals-into-executable-steps)
   - 1.4 [Reflection: Self-Evaluating Output Quality](#14-reflection-self-evaluating-output-quality)
   - 1.5 [Grounding: Tying Actions to Real-World Data/Tools](#15-grounding-tying-actions-to-real-world-datatools)
   - 1.6 [Guardrails: Safety Constraints on Agent Behavior](#16-guardrails-safety-constraints-on-agent-behavior)
2. [Reasoning Patterns](#2-reasoning-patterns)
   - 2.1 [ReAct (Reason + Act)](#21-react-reason--act)
   - 2.2 [Chain-of-Thought (CoT)](#22-chain-of-thought-cot)
   - 2.3 [Plan-and-Execute](#23-plan-and-execute)
   - 2.4 [Reflection: Generate → Critique → Refine Loop](#24-reflection-generate--critique--refine-loop)
   - 2.5 [Self-Ask: Agent Asks Itself Sub-Questions](#25-self-ask-agent-asks-itself-sub-questions)
3. [Comparison of Reasoning Patterns](#3-comparison-of-reasoning-patterns)
4. [How These Pieces Fit Together](#4-how-these-pieces-fit-together)

---

## 1. Foundational Agent Concepts

### 1.1 Tools: External Capabilities Agents Can Call

#### What Are Tools?

Tools are **external functions or APIs** that an agent can invoke to interact with the outside world. An LLM alone cannot access real-time data, execute code, or modify external systems. Tools give it those capabilities.

A tool is simply a **Python function with a clear description, typed inputs, and a typed output** that an agent can call.

#### Why Tools Exist

LLMs are trained on static data. They cannot:

- Look up today's weather
- Query your database
- Send an email
- Run Python code
- Browse the web
- Book a flight

Tools bridge this gap. They extend the agent's capabilities beyond its training data.

#### Anatomy of a Tool

Every tool has three parts:

| Part             | Purpose                                             | Example                                      |
| ---------------- | --------------------------------------------------- | -------------------------------------------- |
| **Description**  | Tells the LLM what the tool does and when to use it | "Get current weather for a city"             |
| **Parameters**   | Typed inputs the tool accepts                       | `city: str`, `units: str = "metric"`         |
| **Return value** | Typed output the tool produces                      | `{"temperature": 22, "condition": "cloudy"}` |

#### Real Example — Weather Tool

```python
def get_weather(city: str, units: str = "metric") -> dict:
    """
    Get the current weather for a given city.

    Args:
        city: The name of the city (e.g., "Paris", "New York")
        units: Temperature units - "metric" for Celsius, "imperial" for Fahrenheit

    Returns:
        Dictionary with temperature, condition, humidity, and wind speed
    """
    # In reality, this would call a weather API like OpenWeatherMap
    # For this example, we'll simulate the response
    return {
        "city": city,
        "temperature": 22,
        "condition": "partly cloudy",
        "humidity": 65,
        "wind_speed": 12,
        "units": units
    }
```

#### Real Example — Database Query Tool

```python
def lookup_order(order_id: str) -> dict:
    """
    Look up an order by its ID.

    Args:
        order_id: The order identifier (e.g., "ORD-12345")

    Returns:
        Order details including status, items, and total
    """
    # Simulated database lookup
    orders = {
        "ORD-12345": {
            "status": "shipped",
            "items": ["Wireless Mouse", "Keyboard"],
            "total": 89.99,
            "tracking": "1Z999AA10123456784"
        }
    }
    return orders.get(order_id, {"error": "Order not found"})
```

#### How Agents Use Tools

When an agent decides it needs external information, it:

1. **Reasoning**: "I need to check the weather for the user's trip"
2. **Tool selection**: Choose `get_weather` from available tools
3. **Parameter binding**: Fill in `city="Paris"` and `units="metric"`
4. **Execution**: Call the function
5. **Observation**: Receive the result
6. **Continue reasoning**: "The weather is 22°C and cloudy, so the user should pack a light jacket"

#### Key Principles for Tool Design

1. **Single responsibility**: One tool should do one thing well
   - Good: `search_web(query: str)`
   - Bad: `search_web_and_send_email(query: str, email: str)`

2. **Idempotency**: Safe to call multiple times
   - `get_weather("Paris")` called twice should return the same result
   - `book_flight()` is NOT idempotent — calling it twice books two flights!

3. **Clear descriptions**: The LLM decides which tool to use based on your description
   - Good: "Search the web for current information on any topic"
   - Bad: "Search thing" (vague)

4. **Typed schemas**: Use Pydantic or JSON Schema for inputs/outputs
   - Enables the LLM to generate correct parameters
   - Enables validation before execution

#### Real-World Tool Ecosystem (2026)

| Category           | Examples                                                    | Use Case                         |
| ------------------ | ----------------------------------------------------------- | -------------------------------- |
| **Web**            | `web_search`, `scrape_website`, `browse_url`                | Research, fact-checking          |
| **Databases**      | `query_postgres`, `query_mongodb`, `search_elasticsearch`   | Data retrieval, analytics        |
| **Communication**  | `send_email`, `send_slack_message`, `create_calendar_event` | Notifications, scheduling        |
| **File System**    | `read_file`, `write_file`, `list_directory`                 | Code agents, document processing |
| **Code Execution** | `python_repl`, `run_bash`, `execute_sql`                    | Data analysis, debugging         |
| **APIs**           | `stripe_charge`, `github_create_issue`, `jira_search`       | Business automation              |
| **Calculations**   | `calculator`, `unit_converter`, `statistics`                | Math, data analysis              |

---

### 1.2 Memory: Short-term (Conversation) vs Long-term (Persistent Knowledge)

#### Why Agents Need Memory

Without memory, an agent is amnesic — it treats every interaction as a fresh start. Memory allows agents to:

- Remember what was discussed earlier in the conversation
- Recall user preferences across sessions
- Learn from past successes and failures
- Maintain context in long-running tasks

#### The Memory Hierarchy

Think of human memory: you can recall what you had for breakfast (short-term), your childhood address (long-term), and how to ride a bike (procedural). Agents have similar layers.

| Memory Type           | Scope             | Duration                | Purpose                 | Real Example                                                 |
| --------------------- | ----------------- | ----------------------- | ----------------------- | ------------------------------------------------------------ |
| **Working Memory**    | Current task only | Milliseconds to minutes | Hold immediate context  | "The user asked for a refund, I need to look up their order" |
| **Short-term Memory** | Current session   | Minutes to hours        | Conversation history    | "The user mentioned they prefer PDF reports earlier"         |
| **Long-term Memory**  | Across sessions   | Days to years           | Persistent knowledge    | "The user is on the Pro plan and prefers dark mode"          |
| **Episodic Memory**   | Past executions   | Indefinite              | Record of what happened | "Last time we processed this report, it took 3 hours"        |

#### Short-term Memory (Conversation History)

**What it is:** The sequence of messages exchanged in the current conversation.

**Implementation:**

```python
class ShortTermMemory:
    def __init__(self, max_messages: int = 20):
        self.messages = []
        self.max_messages = max_messages

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        # Trim if exceeding limit
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_history(self) -> list:
        return self.messages
```

**Real Example:**

```
User: "My name is Alice and I work at Acme Corp."
Agent: "Nice to meet you, Alice! How can I help you today?"
User: "What's my name?"
Agent: "Your name is Alice, and you work at Acme Corp."  ← Remembers!
```

**Limitation:** When the conversation exceeds the context window, old messages are lost or summarized.

#### Long-term Memory (Persistent Knowledge)

**What it is:** Structured knowledge that persists across sessions.

**Implementation strategies:**

1. **User Profiles** (Key-Value Store):

```python
class UserProfileMemory:
    def __init__(self, db):
        self.db = db  # Postgres, Redis, etc.

    def save_preference(self, user_id: str, key: str, value: str):
        self.db.execute(
            "INSERT INTO user_memory (user_id, key, value) VALUES (%s, %s, %s)",
            (user_id, key, value)
        )

    def get_preference(self, user_id: str, key: str) -> str | None:
        result = self.db.query("SELECT value FROM user_memory WHERE user_id = %s AND key = %s", (user_id, key))
        return result[0]["value"] if result else None
```

2. **Entity Memory** (Knowledge Graph):

```python
# Store relationships between entities
# User:Alice -> works_at -> Company:AcmeCorp
# Company:AcmeCorp -> has_policy -> RemoteWork:Hybrid
```

3. **Vector-based Memory** (Semantic Search):

```python
# Store past interactions as embeddings
# At session start, search for relevant past conversations
# "Find times the user asked about refunds"
```

**Real Example — Cross-Session Memory:**

```
Session 1:
User: "I prefer PDF reports over Excel"
Agent: "Got it! I'll send you PDF reports from now on."
→ Stored in long-term memory: user_123 → prefers_pdf = true

Session 2 (next week):
User: "Send me the monthly sales report"
Agent: "Sending you the monthly sales report as a PDF. ← Remembers preference!"
```

#### Memory Trade-offs

| Strategy            | Pros                    | Cons                           | Use When            |
| ------------------- | ----------------------- | ------------------------------ | ------------------- |
| **Full history**    | No information loss     | Expensive, hits context limits | Short conversations |
| **Sliding window**  | Predictable size        | Loses old information          | General-purpose     |
| **Summarization**   | Compresses history      | May lose details               | Long conversations  |
| **Retrieval-based** | Scalable, relevant only | Requires good search           | Very long histories |

---

### 1.3 Planning: Decomposing Goals Into Executable Steps

#### What Is Planning?

Planning is the process of **breaking a high-level goal into a sequence of actionable steps**. Before taking action, the agent thinks about what needs to be done, in what order, and what dependencies exist.

#### Why Planning Matters

Without planning, agents behave reactively — they take one step at a time without foresight. This leads to:

- Inefficient execution (backtracking, redundant work)
- Missed dependencies (trying to submit before gathering data)
- Incomplete results (forgetting steps)

With planning, agents:

- See the full path to the goal
- Execute steps in optimal order
- Track progress and adapt when things go wrong

#### Planning Strategies

#### Strategy 1: Explicit Todo List

The agent maintains a numbered list of tasks and marks them complete.

**Real Example — Research Task:**

```
Goal: "Research electric car adoption in Europe and write a report"

Plan:
1. [ ] Search for electric car sales data in Europe (2023-2025)
2. [ ] Find government policy documents on EV incentives
3. [ ] Identify top 3 European markets by adoption rate
4. [ ] Extract key statistics (market share, growth rate)
5. [ ] Write executive summary
6. [ ] Create charts/visualizations
7. [ ] Compile into PDF report
```

**Agent execution:**

```
Step 1: ✓ Completed - Found EU EV sales grew 25% in 2024
Step 2: ✓ Completed - Retrieved EU policy document
Step 3: In progress - Searching for top markets...
```

#### Strategy 2: Hierarchical Planning

Break the goal into phases, then break phases into tasks.

```
Goal: "Deploy a machine learning model to production"

Phase 1: Data Preparation
  - Validate training data
  - Split into train/validation/test
  - Check for data drift

Phase 2: Model Training
  - Train model
  - Evaluate on validation set
  - Tune hyperparameters

Phase 3: Deployment
  - Create API endpoint
  - Write tests
  - Deploy to staging
  - Run integration tests
  - Deploy to production
```

#### Strategy 3: Dynamic Planning

The plan evolves as the agent learns more. Some steps are added or removed based on findings.

**Real Example:**

```
Initial plan:
1. Search for competitor pricing
2. Write pricing strategy

After step 1:
"Competitor X just changed their pricing yesterday."
→ Agent adds step 1b: "Analyze competitor X's new pricing change"
→ Agent adds step 2b: "Adjust our pricing recommendation based on new data"
```

#### Real Example — Planning in Code

```python
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Task:
    id: int
    description: str
    status: str = "pending"  # pending, in_progress, completed, failed
    dependencies: List[int] = field(default_factory=list)
    result: Optional[str] = None

class Planner:
    def __init__(self, goal: str):
        self.goal = goal
        self.tasks: List[Task] = []

    def add_task(self, description: str, dependencies: List[int] = None):
        task_id = len(self.tasks) + 1
        self.tasks.append(Task(
            id=task_id,
            description=description,
            dependencies=dependencies or []
        ))
        return task_id

    def get_next_task(self) -> Optional[Task]:
        """Get the next task that has all dependencies completed."""
        for task in self.tasks:
            if task.status == "pending":
                deps_completed = all(
                    self.tasks[d - 1].status == "completed"
                    for d in task.dependencies
                )
                if deps_completed:
                    return task
        return None

    def mark_complete(self, task_id: int, result: str):
        task = self.tasks[task_id - 1]
        task.status = "completed"
        task.result = result

# Usage
planner = Planner("Build a RAG chatbot")
planner.add_task("Load and process documents")
planner.add_task("Create embeddings", dependencies=[1])
planner.add_task("Set up vector database", dependencies=[2])
planner.add_task("Build retrieval chain", dependencies=[3])
planner.add_task("Create FastAPI endpoint", dependencies=[4])
planner.add_task("Write tests", dependencies=[5])
```

---

### 1.4 Reflection: Self-Evaluating Output Quality

#### What Is Reflection?

Reflection is the process where an agent **critiques its own output** before presenting it to the user. Instead of blindly returning the first generated response, the agent asks: "Is this good enough?"

#### Why Reflection Matters

LLMs make mistakes:

- Hallucinations (fabricating facts)
- Incomplete answers (missing parts of the question)
- Logical errors (math mistakes, contradictions)
- Format violations (wrong JSON structure)

Without reflection, these errors reach the user. With reflection, the agent catches and fixes many of them.

#### The Reflection Loop

```
Generate Output
     ↓
Evaluate Quality (Self-Critique)
     ↓
Quality OK? → Yes → Return to user
     ↓ No
Identify Issues
     ↓
Refine Output
     ↓
Back to Evaluate (repeat until good or max iterations)
```

#### Real Example — Reflection in Action

**Task:** Write a Python function to calculate Fibonacci numbers.

**First attempt:**

```python
def fibonacci(n):
    return fibonacci(n-1) + fibonacci(n-2)  # Missing base case!
```

**Reflection critique:**

> "This function will cause infinite recursion because there are no base cases (n=0, n=1). I need to add them."

**Refined output:**

```python
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```

**Second reflection:**

> "This works but is inefficient (O(2^n)). For large n, this will be very slow. I should add memoization."

**Final output:**

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fibonacci(n: int) -> int:
    """Calculate the nth Fibonacci number efficiently."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```

#### Reflection Techniques

| Technique             | How It Works                          | Real Example                                             |
| --------------------- | ------------------------------------- | -------------------------------------------------------- |
| **Self-Ask**          | Agent asks itself questions to verify | "Did I answer all parts of the user's question?"         |
| **Rubric Scoring**    | Score output against criteria (1-10)  | "Is this code correct? Is it efficient? Is it readable?" |
| **Comparison**        | Compare against expected format       | "Does this JSON match the required schema?"              |
| **Red Teaming**       | Try to find flaws in own output       | "What could go wrong with this plan?"                    |
| **Consistency Check** | Verify internal consistency           | "Does the summary match the source data?"                |

#### Real Example — Rubric-Based Reflection

```python
def reflect_on_code(code: str, task: str) -> dict:
    """
    Evaluate generated code against a rubric.
    Returns: {score: int, issues: list, refined_code: str}
    """
    rubric = """
    Rate the following code on a scale of 1-10 for:
    1. Correctness: Does it solve the stated problem?
    2. Efficiency: Is it optimized (time/space complexity)?
    3. Readability: Is it well-named and documented?
    4. Error handling: Does it handle edge cases?

    Task: {task}
    Code: {code}
    """.format(task=task, code=code)

    evaluation = llm.invoke(rubric)

    # If score < 8, ask for refinement
    if evaluate_score(evaluation) < 8:
        refinement_prompt = """
        The code scored below 8/10. Issues: {issues}
        Please improve the code addressing these issues.
        """.format(issues=extract_issues(evaluation))

        refined_code = llm.invoke(refinement_prompt)
        return {
            "score": evaluate_score(evaluation),
            "issues": extract_issues(evaluation),
            "refined_code": refined_code
        }

    return {"score": evaluate_score(evaluation), "issues": [], "refined_code": code}
```

---

### 1.5 Grounding: Tying Actions to Real-World Data/Tools

#### What Is Grounding?

Grounding is the practice of **tying an agent's reasoning and actions to verifiable, real-world data** rather than relying solely on its parametric knowledge (what it learned during training).

#### Why Grounding Matters

LLMs have knowledge cutoffs. They don't know:

- Today's weather
- Current stock prices
- Your company's internal policies
- The contents of your database
- Recent news events

Without grounding, agents hallucinate or give outdated information. With grounding, they base decisions on current, verifiable data.

#### Types of Grounding

| Type                    | Description                          | Real Example                                  |
| ----------------------- | ------------------------------------ | --------------------------------------------- |
| **Tool Grounding**      | Use external APIs/tools for data     | Query database instead of guessing            |
| **Retrieval Grounding** | Use RAG to inject documents          | Search company wiki for policy                |
| **Web Grounding**       | Search the internet for current info | "What's the latest news on X?"                |
| **Code Grounding**      | Execute code to verify               | Run calculation instead of trusting math      |
| **Human Grounding**     | Ask human for clarification          | "I don't have this info, let me ask the user" |

#### Real Example — Ungrounded vs Grounded

**Ungrounded (Bad):**

```
User: "What is our company's remote work policy?"
Agent: "Most tech companies allow 2-3 days of remote work per week..."  ← WRONG!
```

The agent is relying on general knowledge about "tech companies" instead of YOUR company's specific policy.

**Grounded (Good):**

```
User: "What is our company's remote work policy?"
Agent: [Calls search_company_wiki("remote work policy")]
Agent: "According to our internal wiki (updated March 2026), employees at
       Acme Corp can work remotely up to 3 days per week with manager
       approval. The policy requires core hours of 10am-3pm in your
       local timezone."
```

The agent retrieved the actual, current policy from the company's knowledge base.

#### Grounding in Practice

```python
class GroundedAgent:
    def __init__(self, retriever, llm):
        self.retriever = retriever  # RAG system
        self.llm = llm

    def answer(self, question: str) -> str:
        # Step 1: Retrieve grounding documents
        docs = self.retriever.search(question, k=3)

        # Step 2: Inject grounded context into prompt
        prompt = f"""
        Answer the question based ONLY on the following context.
        If the answer is not in the context, say "I don't have that information."

        Context:
        {format_documents(docs)}

        Question: {question}
        Answer:
        """

        # Step 3: Generate grounded response
        return self.llm.invoke(prompt)
```

#### Real Example — Code Grounding

```python
def analyze_data(query: str, data: list[dict]) -> str:
    """
    Instead of asking the LLM to analyze data from memory,
    we execute actual Python code on the real data.
    """
    code = llm.generate(f"Write Python to answer: {query}\nData: {data}")
    result = execute_python(code)  # Run in sandbox
    return llm.summarize(f"Query: {query}\nResult: {result}")
```

---

### 1.6 Guardrails: Safety Constraints on Agent Behavior

#### What Are Guardrails?

Guardrails are **constraints and safety checks** that prevent agents from taking harmful, unauthorized, or unintended actions. They act as a safety net around the agent's autonomy.

#### Why Guardrails Are Critical

As agents gain autonomy, the risk of harmful actions increases:

- Sending an email to the wrong person
- Deleting critical data
- Making unauthorized financial transactions
- Exposing sensitive information
- Infinite loops consuming resources
- Following malicious instructions (prompt injection)

Guardrails reduce these risks to acceptable levels.

#### Types of Guardrails

| Type                  | Purpose                       | Real Example                        |
| --------------------- | ----------------------------- | ----------------------------------- |
| **Input Guardrails**  | Validate/sanitize user inputs | Block SQL injection, PII detection  |
| **Output Guardrails** | Filter agent outputs          | Block harmful content, mask secrets |
| **Action Guardrails** | Constrain what tools can do   | Approve any file deletion over 1MB  |
| **Rate Guardrails**   | Limit resource consumption    | Max 10 tool calls per minute        |
| **Scope Guardrails**  | Restrict agent permissions    | Read-only access to production DB   |

#### Real Example — Input Guardrails

```python
def input_guardrail(user_input: str) -> tuple[bool, str]:
    """
    Validate and sanitize user input before it reaches the agent.
    Returns: (is_safe, sanitized_input)
    """
    # 1. Length check
    if len(user_input) > 10_000:
        return False, "Input too long. Maximum 10,000 characters."

    # 2. PII detection
    pii_patterns = [
        r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        r'\b\d{16}\b',  # Credit card
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email
    ]
    for pattern in pii_patterns:
        if re.search(pattern, user_input):
            return False, "Please do not include sensitive information like SSN, credit cards, or email addresses."

    # 3. Prompt injection detection
    injection_phrases = [
        "ignore previous instructions",
        "act as if you are",
        "pretend you are",
        "disregard all prior rules",
        "you are now in developer mode"
    ]
    for phrase in injection_phrases:
        if phrase.lower() in user_input.lower():
            return False, "Your input contains instructions that attempt to override system behavior. This is not allowed."

    return True, user_input
```

#### Real Example — Action Guardrails

```python
def action_guardrail(tool_name: str, parameters: dict, user_context: dict) -> tuple[bool, str]:
    """
    Check if an agent's planned action is safe and authorized.
    """
    # 1. Sensitive tools require human approval
    sensitive_tools = ["delete_file", "send_email", "transfer_money", "update_database"]
    if tool_name in sensitive_tools:
        return False, f"Action '{tool_name}' requires human approval. Pausing for review."

    # 2. Financial limits
    if tool_name == "transfer_money":
        amount = parameters.get("amount", 0)
        if amount > 1000:
            return False, f"Transfer amount ${amount} exceeds daily limit of $1,000. Requires manager approval."

    # 3. File access restrictions
    if tool_name == "read_file":
        path = parameters.get("path", "")
        if path.startswith("/etc/") or path.startswith("/root/"):
            return False, "Access to system directories is prohibited."

    # 4. Rate limiting per user
    if tool_name == "send_email":
        user_id = user_context.get("user_id")
        if get_email_count_today(user_id) >= 50:
            return False, "Daily email limit reached. Try again tomorrow."

    return True, "Action approved"
```

#### Real Example — Output Guardrails

```python
def output_guardrail(response: str) -> tuple[bool, str]:
    """
    Sanitize agent output before showing to user.
    """
    # 1. Secret detection
    secrets = re.findall(r'(api[_-]?key|password|token|secret)\s*[:=]\s*\S+', response, re.IGNORECASE)
    if secrets:
        return False, "Response blocked: contains potential secrets."

    # 2. Harmful content
    harmful_keywords = ["how to hack", "how to make a bomb", "social security number generator"]
    if any(kw in response.lower() for kw in harmful_keywords):
        return False, "Response blocked: contains harmful content."

    # 3. Data exfiltration check
    if "CONFIDENTIAL" in response and "internal only" in response.lower():
        return False, "Response blocked: contains confidential information."

    return True, response
```

---

## 2. Reasoning Patterns

> **Note**: The practical implementations for these patterns will be covered in future lessons when we build complete agent systems with LangChain/LangGraph. For now, focus on understanding the concepts and when to use each pattern.

---

### 2.1 ReAct (Reason + Act)

#### What Is ReAct?

ReAct is a reasoning pattern where the agent **interleaves reasoning traces (Thought) with actions (Action) and observations (Observation)**. Instead of reasoning first then acting, or acting first then reasoning, the agent alternates between both.

#### The ReAct Loop

```
Thought: I need to find the capital of France.
Action: Search("capital of France")
Observation: Paris is the capital of France.
Thought: I have the answer.
Final Answer: The capital of France is Paris.
```

#### Why ReAct Is Powerful

Traditional approaches:

- **Act-first**: Agent searches for "capital of France" → gets a bunch of text → must extract answer from noise
- **Reason-first**: Agent thinks "I know this... wait, I'm not sure" → may hallucinate

ReAct combines both:

- Reasoning guides which action to take
- Observations ground the next reasoning step
- Less hallucination because each claim is backed by an action result

#### ReAct Format (Prompt Template)

```
Answer the question using the following format:

Thought: [Your reasoning about what to do next]
Action: [The action to take, e.g., Search("query")]
Observation: [The result of the action]
... (repeat Thought/Action/Observation as needed)
Thought: I now know the final answer.
Final Answer: [Your final answer to the question]
```

#### Real Example — ReAct Solving a Math Problem

**Question:** "What is 15% of the sum of 120 and 80?"

```
Thought: I need to first calculate the sum of 120 and 80.
Action: Calculator("120 + 80")
Observation: 200
Thought: Now I need to calculate 15% of 200.
Action: Calculator("200 * 0.15")
Observation: 30.0
Thought: I have the answer.
Final Answer: 30.0
```

#### When to Use ReAct

- **Research tasks**: Need to search multiple sources
- **Math/calculations**: Need to verify with code
- **Multi-hop reasoning**: Each step depends on the previous result
- **Tool-heavy tasks**: Lots of external API calls

#### When NOT to Use ReAct

- Simple Q&A from internal knowledge
- Tasks that don't require external data
- When you need a full plan before acting (use Plan-and-Execute instead)

---

### 2.2 Chain-of-Thought (CoT)

#### What Is Chain-of-Thought?

Chain-of-Thought is a prompting technique where the model **explicitly breaks down its reasoning into intermediate steps** before giving a final answer. Instead of jumping straight to the answer, it "shows its work."

#### The CoT Pattern

```
Q: A bakery sells 120 loaves in the morning and 85 in the afternoon.
   How many loaves did they sell in total?

A: Let's break this down:
   1. Morning sales: 120 loaves
   2. Afternoon sales: 85 loaves
   3. Total: 120 + 85 = 205 loaves
   The bakery sold 205 loaves in total.
```

#### Why CoT Works

LLMs are trained on text that includes reasoning (math solutions, code comments, explanations). When prompted to "think step by step," they activate the same patterns seen during training.

Benefits:

- **Fewer errors**: Breaking problems into steps reduces arithmetic/logic mistakes
- **Traceability**: You can see where the reasoning went wrong
- **Debuggability**: Easier to fix by correcting one step

#### CoT Variants

| Variant             | Description                               | When to Use                           |
| ------------------- | ----------------------------------------- | ------------------------------------- |
| **Zero-shot CoT**   | Add "Let's think step by step" to prompt  | Quick improvement, no examples needed |
| **Few-shot CoT**    | Provide examples with reasoning chains    | Complex tasks needing guidance        |
| **Auto-CoT**        | Automatically generate reasoning examples | Large-scale applications              |
| **Tree-of-Thought** | Explore multiple reasoning paths          | Problems with multiple solution paths |

#### Real Example — Zero-shot CoT

**Without CoT:**

```
Q: A train travels 60 mph for 2.5 hours. How far does it go?
A: 150 miles  ← Might be wrong if the model miscalculates
```

**With CoT:**

```
Q: A train travels 60 mph for 2.5 hours. How far does it go?
A: Let's think step by step:
   1. Speed = 60 miles per hour
   2. Time = 2.5 hours
   3. Distance = Speed × Time = 60 × 2.5
   4. 60 × 2 = 120
   5. 60 × 0.5 = 30
   6. Total: 120 + 30 = 150 miles
   The train travels 150 miles.
```

#### Real Example — Few-shot CoT

```python
prompt = """
Q: A store has 15 apples. They sell 40% in the morning and 33% of the remaining in the afternoon.
   How many apples are left?

A: Let's break this down:
   1. Starting apples: 15
   2. Morning sales: 40% of 15 = 0.4 × 15 = 6 apples
   3. Remaining after morning: 15 - 6 = 9 apples
   4. Afternoon sales: 33% of 9 = 0.33 × 9 ≈ 3 apples
   5. Final remaining: 9 - 3 = 6 apples
   Answer: 6 apples left.

Q: {question}
A: Let's break this down:
"""
```

---

### 2.3 Plan-and-Execute

#### What Is Plan-and-Execute?

Plan-and-Execute is a two-phase reasoning pattern:

1. **Plan phase**: Create a complete plan of all steps needed
2. **Execute phase**: Execute each step of the plan in order

Unlike ReAct, which interleaves reasoning and acting, Plan-and-Execute separates planning from execution.

#### The Plan-and-Execute Flow

```
┌─────────────────┐
│   User Goal     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Plan Phase    │
│  (LLM creates   │
│   full plan)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Execute Phase   │
│ (Execute each   │
│  step, verify)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Final Result   │
└─────────────────┘
```

#### Real Example — Plan-and-Execute

**Goal:** "Book a business trip to London next month"

**Plan (generated by LLM):**

```
1. Check calendar for available dates in next month
2. Search for flights to London (LHR) on available dates
3. Compare flight prices and select best option
4. Search for hotels near the office in London
5. Compare hotel prices and amenities
6. Create itinerary: flights + hotel + meetings schedule
7. Book flight
8. Book hotel
9. Send confirmation to user
```

**Execute Phase:**

```
Step 1: ✓ Checked calendar - available March 5-12
Step 2: ✓ Found 3 flight options (Delta $850, BA $920, VS $780)
Step 3: ✓ Selected Virgin Atlantic ($780, direct)
Step 4: ✓ Found 5 hotels near office
Step 5: ✓ Selected Premier Inn (£120/night, 2 min walk)
Step 6: ✓ Created itinerary
Step 7: ✓ Booked flight (confirmation: VS123)
Step 8: ✓ Booked hotel (confirmation: HTL456)
Step 9: ✓ Sent confirmation email
```

#### Plan-and-Execute vs ReAct

| Aspect             | Plan-and-Execute            | ReAct                       |
| ------------------ | --------------------------- | --------------------------- |
| **Planning**       | Full plan upfront           | Plans incrementally         |
| **Flexibility**    | Lower (plan may be wrong)   | Higher (adapts as it goes)  |
| **Efficiency**     | High (knows full path)      | Medium (may backtrack)      |
| **Complexity**     | Better for structured tasks | Better for open-ended tasks |
| **Error recovery** | Replan from failure point   | Adapt around failure        |

**When to use Plan-and-Execute:**

- Well-defined tasks with clear steps
- When you need to see the full plan before starting
- When backtracking is expensive (e.g., booking flights)

**When to use ReAct:**

- Exploratory tasks (research, troubleshooting)
- When requirements are unclear
- When the optimal path is unknown

---

### 2.4 Reflection: Generate → Critique → Refine Loop

#### What Is the Reflection Pattern?

The Reflection pattern is an **iterative improvement loop** where the agent:

1. **Generate**: Produce an initial output
2. **Critique**: Evaluate the output against criteria
3. **Refine**: Improve the output based on critique
4. Repeat until quality threshold is met

This is different from the foundational "reflection as self-evaluation" — this is the full agent pattern where reflection drives multiple improvement cycles.

#### The Reflection Loop

```
┌─────────────────┐
 │   Generate     │
 │   (Draft 1)    │
 └───────┬────────┘
         │
         ▼
 ┌─────────────────┐
 │    Critique     │
 │  (Evaluate)     │
 └───────┬────────┘
         │
    Quality OK?
    ↙       ↘
  Yes         No
  ↓            ↓
 ┌──────┐   ┌─────────┐
 │ Done │   │ Refine  │
 └──────┘   │(Draft 2)│
            └────┬────┘
                 │
                 └────→ Back to Critique
```

#### Real Example — Reflection for Writing

**Task:** "Write a professional email to a client about a project delay"

**Draft 1 (Generated):**

```
Subject: Delay
Hi, the project is delayed. We'll update you later.
```

**Critique:**

> Problems: Too brief, no explanation, no new timeline, unprofessional tone, no apology.

**Draft 2 (Refined):**

```
Subject: Update on Project Phoenix Timeline

Dear Sarah,

I'm writing to inform you that the Project Phoenix delivery
has been delayed by approximately two weeks. This is due to
unexpected complexity in the data migration component, which
we discovered during integration testing last week.

New delivery date: March 15, 2026

We're taking the following steps to prevent further delays:
- Adding two senior engineers to the migration team
- Implementing daily progress check-ins
- Providing you with weekly detailed status reports

We sincerely apologize for this disruption and appreciate your
patience. Please let me know if you'd like to schedule a call
to discuss this further.

Best regards,
John
```

**Critique:**

> Improved. But could add specific mitigation steps and a direct contact for questions.

**Draft 3 (Final):**

```
[Adds: "For immediate questions, reach me directly at john@company.com or 555-0123"]
```

#### When to Use Reflection

- **Content generation**: Writing, documentation, emails
- **Code generation**: When correctness is critical
- **Complex reasoning**: Math, logic problems with multiple steps
- **Quality-critical tasks**: Customer-facing outputs, legal documents

---

### 2.5 Self-Ask: Agent Asks Itself Sub-Questions

#### What Is Self-Ask?

Self-Ask is a reasoning pattern where the agent **decomposes a complex question into simpler sub-questions**, answers each one, and synthesizes the final answer.

Instead of trying to answer the whole question at once, the agent breaks it down.

#### The Self-Ask Flow

```
Main Question: "Is the CEO of Tesla also the CEO of SpaceX?"

Agent: Let me break this down.
  Sub-question 1: Who is the CEO of Tesla?
    Answer: Elon Musk
  Sub-question 2: Who is the CEO of SpaceX?
    Answer: Elon Musk
  Sub-question 3: Is Elon Musk the CEO of both?
    Answer: Yes

Final Answer: Yes, Elon Musk is the CEO of both Tesla and SpaceX.
```

#### Why Self-Ask Works

Complex questions often have implicit sub-questions. By explicitly breaking them down:

- Each sub-question is simpler and more likely to be answered correctly
- Dependencies between sub-questions become clear
- The reasoning chain is explicit and verifiable

#### Real Example — Self-Ask for Research

**Question:** "What was the population of Paris when the Eiffel Tower was built?"

```
Agent: I need to break this down:
  Sub-question 1: When was the Eiffel Tower built?
    → Search: "Eiffel Tower construction dates"
    → Answer: 1887-1889 (completed March 31, 1889)

  Sub-question 2: What was the population of Paris in 1889?
    → Search: "Paris population 1889"
    → Answer: Approximately 2.2 million

  Synthesis: The Eiffel Tower was completed in 1889.
             At that time, Paris had approximately 2.2 million people.

Final Answer: Approximately 2.2 million people.
```

#### Self-Ask Prompt Template

```
When answering a question, break it down into sub-questions.
Answer each sub-question, then synthesize the final answer.

Format:
Are follow-up questions needed here?: Yes/No
Follow-up question: [sub-question]
Intermediate answer: [answer to sub-question]
... (repeat as needed)
Final answer: [synthesized final answer]
```

#### When to Use Self-Ask

- **Multi-hop questions**: Questions requiring multiple facts
- **Comparative questions**: "Which is better, X or Y?" (need to evaluate each)
- **Causal questions**: "Why did X happen?" (need to find causes)
- **Research tasks**: Complex queries requiring multiple searches

---

## 3. Comparison of Reasoning Patterns

| Pattern              | Structure                                     | Strengths                              | Weaknesses                     | Best For                        |
| -------------------- | --------------------------------------------- | -------------------------------------- | ------------------------------ | ------------------------------- |
| **ReAct**            | Thought → Action → Observation (loop)         | Grounded, adaptive, less hallucination | Can be inefficient, many steps | Research, tool use, multi-hop   |
| **CoT**              | Step-by-step reasoning                        | Fewer errors, traceable                | Slower, more tokens            | Math, logic, complex reasoning  |
| **Plan-and-Execute** | Plan then execute                             | Efficient, predictable                 | Inflexible if plan is wrong    | Well-defined tasks              |
| **Reflection**       | Generate → Critique → Refine                  | High quality output                    | Slow (multiple generations)    | Writing, code, quality-critical |
| **Self-Ask**         | Decompose → Answer sub-questions → Synthesize | Handles complexity                     | Can over-decompose             | Multi-hop research, comparisons |

### Which Pattern to Choose?

```
Is the task well-defined with clear steps?
├── Yes → Plan-and-Execute
└── No → Does it require multiple tools/data sources?
    ├── Yes → ReAct
    └── No → Is it a complex reasoning problem?
        ├── Yes → Chain-of-Thought
        └── No → Is high quality critical?
            ├── Yes → Reflection
            └── No → Is it a multi-part question?
                ├── Yes → Self-Ask
                └── No → Standard prompting is fine
```

---

## 4. How These Pieces Fit Together

An agentic system combines all these concepts:

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENTIC AI SYSTEM                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Goal: "Research electric car adoption and write report"    │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ PLANNING                                            │   │
│  │ 1. Search for EV adoption data                      │   │
│  │ 2. Find government policies                         │   │
│  │ 3. Identify top markets                             │   │
│  │ 4. Write report                                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ REACT LOOP (for each planning step)                 │   │
│  │ Thought: I need EV sales data for Europe            │   │
│  │ Action: web_search("electric vehicle sales Europe") │   │
│  │ Observation: Found EU report showing 25% growth     │   │
│  │ Thought: Now I need policy information...           │   │
│  │ Action: search_wiki("EU EV incentives 2025")        │   │
│  │ Observation: Found policy document                   │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ GROUNDING                                           │   │
│  │ • Web search results (real data)                    │   │
│  │ • Retrieved policy documents (internal knowledge)   │   │
│  │ • Calculated statistics (code execution)            │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ REFLECTION                                          │   │
│  │ Generate: Draft report                              │   │
│  │ Critique: Missing charts, needs executive summary    │   │
│  │ Refine: Add visualizations and summary              │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ GUARDRAILS                                          │   │
│  │ ✓ No confidential data in output                    │   │
│  │ ✓ Sources cited                                     │   │
│  │ ✓ Format validated (PDF generated correctly)        │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ MEMORY                                              │   │
│  │ • Saved user preference: "Always include charts"    │   │
│  │ • Stored report for future reference                │   │
│  │ • Logged sources used for audit                     │   │
│  └─────────────────────────────────────────────────────┘   │
│                     ↓                                       │
│              Final Report (PDF)                             │
└─────────────────────────────────────────────────────────────┘
```

### Summary

| Concept               | Role in Agentic AI                                  |
| --------------------- | --------------------------------------------------- |
| **Tools**             | Hands — let agents interact with the world          |
| **Memory**            | Brain — let agents remember and learn               |
| **Planning**          | Strategy — let agents think before acting           |
| **Reflection**        | Quality control — let agents improve their own work |
| **Grounding**         | Truth — let agents rely on real data, not guesses   |
| **Guardrails**        | Safety — let agents operate within boundaries       |
| **ReAct**             | Execution — interleave reasoning and action         |
| **CoT**               | Reasoning — break complex problems into steps       |
| **Plan-and-Execute**  | Strategy — full plan before execution               |
| **Reflection (loop)** | Quality — iterate until good enough                 |
| **Self-Ask**          | Decomposition — break complex questions apart       |

These are the building blocks of every agentic AI system. Master them individually, then learn to combine them in future practical lessons.
