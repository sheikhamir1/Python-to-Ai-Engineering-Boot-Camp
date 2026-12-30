# """
# 02_memory.py -- Memory: Short-term vs Long-term
# ==============================================

# What you will learn:
#   - What memory means in an agent system
#   - Short-term memory: conversation history (LangChain ConversationBufferMemory)
#   - Long-term memory: persistent facts across sessions (LangGraph checkpointing)
#   - How an LLM-powered agent uses memory to give personalized responses
#   - How LangChain/LangGraph implement memory under the hood

# Key distinction:
#   - Short-term memory = "what we talked about 5 minutes ago"
#   - Long-term memory = "what we know about this user from previous sessions"
# """

from __future__ import annotations
import json
import os
import uuid
from typing import Any , Dict ,List , Optional
import ollama

# ---------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------
# (configured via Ollama Desktop settings)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA_HOST)

# """
# ============================================================
#               MEMORY: SHORT-TERM vs LONG-TERM
# ============================================================

#   SHORT-TERM MEMORY (Working Memory / Conversation Buffer):
#     - What: The last N messages in the current conversation
#     - Scope: Current session only
#     - LangChain equivalent: ConversationBufferMemory
#     - LangGraph equivalent: In-memory state / checkpoint
#     - Analogy: "What were we just talking about?"
#     - Lifetime: Minutes to hours

#   LONG-TERM MEMORY (Persistent Memory):
#     - What: Structured facts that persist across sessions
#     - Scope: Across days, weeks, months
#     - LangChain equivalent: User profiles, entity memory
#     - LangGraph equivalent: Postgres/SQLite checkpoint store
#     - Analogy: "What do we know about this user?"
#     - Lifetime: Days to years

#   WHY IT MATTERS:
#     Without memory, every conversation starts fresh.
#     The agent has no idea who you are or what you discussed.
#     With memory, agents can be personalized and contextual.

# ============================================================
# """


# ---------------------------------------------------------------
# SHORT-TERM MEMORY -- conversation history
# ---------------------------------------------------------------
class ShortTermMemory:
    """
    Mirrors LangChain's ConversationBufferMemory.
    Stores the last N messages in the current conversation.
    """

    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: List[Dict[str, str]] = []

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_history(self) -> List[Dict[str, str]]:
        return list(self.messages)

    def to_prompt_context(self) -> str:
        """Format history for injection into an LLM prompt."""
        return "\n".join(f"{m['role'].upper()}: {m['content']}" for m in self.messages)

    def clear(self) -> None:
        self.messages = []



# ---------------------------------------------------------------
# LONG-TERM MEMORY -- persistent user profiles
# ---------------------------------------------------------------
class LongTermMemory:
    """
    Mirrors LangGraph's persistent checkpointing and LangSmith user profiles.
    Stores structured facts across sessions using a JSON file.
    In production, this would be Postgres, Redis, or a vector DB.
    """

    def __init__(self, storage_path: str = "long_term_memory.json"):
        self.storage_path = storage_path
        self._store: Dict[str, Dict[str, str]] = self._load()

    def _load(self) -> Dict[str, Dict[str, str]]:
        if os.path.exists(self.storage_path):
            with open(self.storage_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save(self) -> None:
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._store, f, indent=2, ensure_ascii=False)

    def save(self, user_id: str, key: str, value: str) -> None:
        if user_id not in self._store:
            self._store[user_id] = {}
        self._store[user_id][key] = value
        self._save()

    def get(self, user_id: str, key: str) -> Optional[str]:
        return self._store.get(user_id, {}).get(key)

    def get_all(self, user_id: str) -> Dict[str, str]:
        return dict(self._store.get(user_id, {}))

    def clear_user(self, user_id: str) -> None:
        self._store.pop(user_id, None)
        self._save()



# ---------------------------------------------------------------
# AGENT LOOP WITH MEMORY
# ---------------------------------------------------------------
SYSTEM_PROMPT_WITH_MEMORY = """You are a helpful personal assistant.

You have access to:
  - SHORT-TERM MEMORY: The recent conversation history
  - LONG-TERM MEMORY: Persistent facts about the user from previous sessions

Use this memory to give personalized, context-aware responses.
If you don't know something from memory, say so.

{memory_context}
"""


def extract_facts_with_llm(user_message: str, existing_profile: Dict[str, str], model: str) -> Dict[str, str]:
    """
    Use the LLM to extract new facts from the user message.
    Returns only NEW facts not already in existing_profile.
    """
    profile_str = "\n".join(f"- {k}: {v}" for k, v in existing_profile.items()) if existing_profile else "No facts yet."
    extraction_prompt = f"""Given the user's message and existing facts, extract any NEW facts about the user.
Return ONLY a JSON object with new facts. Do not repeat existing facts.
If no new facts, return empty JSON: {{}}

Existing facts:
{profile_str}

User message: "{user_message}"

Return JSON like: {{"name": "Bob", "workplace": "Acme Corp"}}"""

    try:
        response = client.chat(
            model=model,
            messages=[{"role": "user", "content": extraction_prompt}],
            options={"temperature": 0.0},
        )
        content = response["message"]["content"].strip()
        start = content.find("{")
        end = content.rfind("}") + 1
        if start != -1 and end > start:
            new_facts = json.loads(content[start:end])
            if isinstance(new_facts, dict):
                return {k: str(v) for k, v in new_facts.items() if k not in existing_profile}
    except Exception:
        pass
    return {}


def run_agent_with_memory(
    user_message: str,
    short_term: ShortTermMemory,
    long_term: LongTermMemory,
    user_id: str,
    model: str = None,
) -> str:
    """
    Run an LLM-powered agent that uses both short-term and long-term memory.
    This mirrors how LangChain/LangGraph inject memory into agent prompts.
    """
    if model is None:
        model = OLLAMA_MODEL

    # Build memory context
    memory_context_parts = []

    # Short-term: recent conversation
    history = short_term.get_history()
    if history:
        history_str = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history)
        memory_context_parts.append(f"Recent conversation:\n{history_str}")

    # Long-term: persistent user facts
    profile = long_term.get_all(user_id)
    if profile:
        profile_str = "\n".join(f"- {k}: {v}" for k, v in profile.items())
        memory_context_parts.append(f"\nWhat I know about you (from previous sessions):\n{profile_str}")

    memory_context = "\n\n".join(memory_context_parts) if memory_context_parts else "No memory available yet."

    # Build prompt
    system_prompt = SYSTEM_PROMPT_WITH_MEMORY.format(memory_context=memory_context)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message},
    ]

    # Add user message to short-term memory
    short_term.add("user", user_message)

    print(f"\n{'='*70}")
    print(f"USER: {user_message}")
    print(f"{'='*70}")

    # Show what memory the LLM sees
    print("\n[MEMORY INJECTED INTO LLM PROMPT]:")
    print(f"  Short-term messages: {len(history)} messages")
    print(f"  Long-term facts: {len(profile)} facts")
    for key, value in profile.items():
        print(f"    - {key}: {value}")

    # Call LLM
    response = client.chat(model=model, messages=messages, options={"temperature": 0.5})
    assistant_reply = response["message"]["content"].strip()

    # Save assistant reply to short-term memory
    short_term.add("assistant", assistant_reply)

    # --- NEW: Extract and save long-term facts from this interaction ---
    print("\n[LONG-TERM MEMORY UPDATE]:")
    new_facts = extract_facts_with_llm(user_message, profile, model)
    if new_facts:
        for key, value in new_facts.items():
            long_term.save(user_id, key, value)
            print(f"  Saved new fact: {key} = {value}")
    else:
        print("  No new facts extracted from this message.")

    print(f"\n[ASSISTANT]: {assistant_reply}")
    return assistant_reply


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
    print("  02_memory.py -- Short-term vs Long-term Memory")
    print("=" * 70)

    is_running, detected_model, available_models = check_ollama()

    if not is_running:
        print("\n[Ollama not available -- showing memory structure only]")
        # Show memory structure without LLM
        stm = ShortTermMemory(max_messages=6)
        stm.add("user", "My name is Alice")
        stm.add("assistant", "Nice to meet you, Alice!")
        stm.add("user", "I prefer PDF reports")
        print("\nShort-term memory contents:")
        for msg in stm.get_history():
            print(f"  [{msg['role'].upper()}]: {msg['content']}")

        ltm = LongTermMemory(storage_path="02_memory_fallback.json")
        ltm.save("alice_123", "name", "Alice")
        ltm.save("alice_123", "preferred_format", "PDF")
        ltm.save("alice_123", "plan", "Pro")
        print("\nLong-term memory contents:")
        for k, v in ltm.get_all("alice_123").items():
            print(f"  {k}: {v}")
        print(f"\nSaved to: {ltm.storage_path}")
        print("\nTo run with LLM:")
        print("  1. Make sure Ollama Desktop is running")
        print(f"  2. Models are stored in: D:\\Coding\\Ollama Models")
        print(f"  3. Available models: {available_models}")
        return

    print(f"\n[Ollama connected] Using model: {detected_model}, Available models: {available_models}")
    if detected_model != OLLAMA_MODEL:
        print(f"  (Note: '{OLLAMA_MODEL}' not found, using '{detected_model}' instead)")

    # Use a unique user ID so we don't pollute existing memory
    user_id = f"demo_user_{uuid.uuid4().hex[:8]}"
    short_term = ShortTermMemory(max_messages=20)
    long_term = LongTermMemory(storage_path="02_memory_demo.json")

    # --- Simulate a NEW user first meeting ---
    print("\n" + "-" * 70)
    print("SCENARIO 1: First meeting -- agent has no long-term memory")
    print("-" * 70)
    run_agent_with_memory("Hi, my name is Rohan. I work at IT TCS.", short_term, long_term, user_id, model=detected_model)

    # --- User shares preferences ---
    print("\n" + "-" * 70)
    print("SCENARIO 2: User shares preferences -- agent saves to long-term memory")
    print("-" * 70)
    run_agent_with_memory("I prefer PDF reports and I'm on the Pro plan.", short_term, long_term, user_id, model=detected_model)

    # --- Simulate a NEW session (new short-term memory, same long-term) ---
    print("\n" + "-" * 70)
    print("SCENARIO 3: New session -- agent loads long-term memory")
    print("-" * 70)
    print("(Short-term memory reset, but long-term memory persists)")
    short_term_new = ShortTermMemory(max_messages=20)
    run_agent_with_memory("Hi again! Can you send me the sales report?", short_term_new, long_term, user_id, model=detected_model)
    run_agent_with_memory("who i am tell me about my self", short_term_new, long_term, user_id, model=detected_model)
    run_agent_with_memory("my favourite color is white", short_term_new, long_term, user_id, model=detected_model)
    run_agent_with_memory("tell me about my self.", short_term_new, long_term, user_id, model=detected_model)

    # --- Show the long-term memory that was built up ---
    print("\n" + "-" * 70)
    print("FULL LONG-TERM MEMORY PROFILE:")
    print("-" * 70)
    profile = long_term.get_all(user_id)
    for k, v in profile.items():
        print(f"  {k}: {v}")
    print(f"\nStored in: {long_term.storage_path}")

    print("\n" + "=" * 70)
    print("Key Takeaway:")
    print("  - Short-term memory = current conversation (resets each session)")
    print("  - Long-term memory = persistent user facts (survives sessions)")
    print("  - LangChain: ConversationBufferMemory + user profiles")
    print("  - LangGraph: checkpointing + persistent state stores")
    print("=" * 70)


if __name__ == "__main__":
    main()

