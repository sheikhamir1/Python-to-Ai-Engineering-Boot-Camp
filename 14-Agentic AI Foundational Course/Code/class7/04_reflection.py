"""
04_reflection.py -- Reflection: Self-Evaluating Output Quality
=============================================================

What you will learn:
  - What reflection means in agent systems
  - How agents critique their own output
  - The Generate -> Critique -> Refine loop
  - How LangSmith Engine and LangChain evaluation chains implement this
  - A working demo: LLM generates output -> LLM judges it -> refines if needed

Key distinction:
  - Generation = "create something"
  - Reflection = "evaluate what I created"
  - Refinement = "improve what I created"
  - The SAME LLM can do all three, or a separate judge LLM can evaluate
"""
from __future__ import annotations
import json
import os
import re
import time
from typing import Any, Dict , List
import ollama

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
client = ollama.Client(host=OLLAMA_HOST)

# """
# ============================================================
#           REFLECTION: SELF-EVALUATING OUTPUT QUALITY
# ============================================================

#   WHAT IS REFLECTION?
#     Reflection is when an agent evaluates its own output
#     and improves it if needed.

#   THE REFLECTION LOOP:

#     Generate -> Critique -> Refine -> Critique -> ... -> Accept

#    1. Generate: Create initial output
#    2. Critique: Evaluate against criteria (1-10 scale)
#    3. Refine: Improve output based on critique
#    4. Repeat until quality threshold is met

#   WHY REFLECTION MATTERS:
#     LLMs make mistakes:
#       - Hallucinations (fabricated facts)
#       - Incomplete answers
#       - Logical errors
#       - Format violations
#     Reflection catches many of these before the user sees.

#   IN LANGCHAIN/LANGGRAPH:
#     - LangChain: ReflectionChain, RefineChain
#     - LangSmith: Tuned Evaluators, Engine
#     - LLM-as-judge: Use one LLM to evaluate another's output

# ============================================================
# """


# ---------------------------------------------------------------
# LLM CALL HELPER
# ---------------------------------------------------------------
def llm_call(prompt: str, system: str = "You are a helpful assistant.", temperature: float = 0.3, model: str = OLLAMA_MODEL) -> str:
    """Raw Ollama call."""
    response = client.chat(
        model=model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        options={"temperature": temperature},
    )
    return response["message"]["content"].strip()


# ---------------------------------------------------------------
# REFLECTION: Generate -> Critique -> Refine
# ---------------------------------------------------------------
def reflect_on_output(
    original_prompt: str,
    output: str,
    criteria: List[str],
    model: str = OLLAMA_MODEL,
) -> Dict[str, Any]:
    """
    Ask the LLM to critique its own output against criteria.
    This is what LangSmith's evaluation and LangChain's ReflectionChain do.
    """
    criteria_str = ", ".join(criteria)
    judge_prompt = f"""You are an impartial evaluator. Rate the following response
on a scale of 1-10 for each criterion: {criteria_str}

Original request: {original_prompt}
Response to evaluate:
{output}

Respond ONLY with valid JSON (no extra text):
{{
  "scores": {{"criterion_name": score, ...}},
  "average_score": <float>,
  "issues": ["issue 1", "issue 2"],
  "decision": "accept" or "refine",
  "refinement_instructions": "How to improve (only if refine)"
}}"""

    raw = llm_call(judge_prompt, system="You are an impartial evaluator. Respond ONLY with valid JSON.", temperature=0.0, model=model)

    # Try to parse JSON
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Fallback
    return {
        "scores": {c: 5 for c in criteria},
        "average_score": 5.0,
        "issues": ["Could not parse evaluation"],
        "decision": "accept",
        "refinement_instructions": "",
    }


def reflection_loop(
    original_prompt: str,
    generation_func: Any,
    criteria: List[str],
    max_iterations: int = 5,
    model: str = OLLAMA_MODEL,
) -> tuple[str, Dict[str, Any]]:
    """
    Full reflection loop: Generate -> Critique -> Refine -> ...
    This is what LangChain's ReflectionChain and LangSmith Engine do.
    """
    output = generation_func(original_prompt)
    all_evaluations = []

    for i in range(max_iterations):
        print(f"\n  [Reflection] Iteration {i+1}:")
        print(f"  [Output]: {output[:]}{'...' if len(output) > 100 else ''}")

        evaluation = reflect_on_output(original_prompt, output, criteria, model=model)
        avg = evaluation.get("average_score", 0)
        decision = evaluation.get("decision", "accept")
        issues = evaluation.get("issues", [])

        print(f"  [Score]: {avg}/10")
        print(f"  [Decision]: {decision}")
        print(f"  [Issues]: {issues}")

        all_evaluations.append(evaluation)

        if decision == "accept" or avg >= 8.0:
            print(f"  [Status]: Output accepted!")
            return output, evaluation

        if i < max_iterations - 1:
            instructions = evaluation.get("refinement_instructions", "Improve the output.")
            refine_prompt = f"""Original request: {original_prompt}
                Previous response: {output}

                Feedback: {instructions}

                Please provide an improved response addressing the feedback."""
            print(f"  [Refining output...]")
            output = generation_func(refine_prompt)

    return output, all_evaluations[-1]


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
    print("  04_reflection.py -- Self-Evaluating Output Quality")
    print("=" * 70)

    is_running, detected_model, available_models = check_ollama()
    if not is_running:
        print("\n[Ollama not available -- showing reflection logic only]")
        print(f"  Make sure Ollama Desktop is running and models are in: D:\\Coding\\Ollama Models")
        print("\nExample reflection flow:")
        print("  1. Generate: 'A vector database stores vectors.'")
        print("  2. Critique: Score 5/10 -- too brief, lacks detail")
        print("  3. Refine: 'A vector database stores data as high-dimensional")
        print("     vectors, enabling semantic similarity search for RAG...'")
        print("  4. Critique: Score 8/10 -- accepted")
        return

    print(f"[Ollama connected] Using model: {detected_model}")

    def generate(prompt: str) -> str:
        return llm_call(prompt, system="You are a technical writer. Be accurate and detailed.", temperature=0.5, model=detected_model)

    # --- DEMO 1: Simple reflection ---
    print("\n" + "-" * 70)
    print("DEMO 1: LLM generates output -> evaluates -> refines")
    print("-" * 70)
    print("Task: 'Explain what a vector database is in 3 sentences'\n")

    criteria = ["correctness", "completeness", "clarity"]
    result, final_eval = reflection_loop(
        original_prompt="Explain what a vector database is in exactly 5 sentences.",
        generation_func=generate,
        criteria=criteria,
        max_iterations=5,
        model=detected_model,
    )

    print(f"\n{'='*70}")
    print("FINAL OUTPUT:")
    print("=" * 70)
    print(result)
    print(f"\nFinal score: {final_eval.get('average_score', 'N/A')}/10")

    # --- DEMO 2: Code generation with reflection ---
    print("\n" + "-" * 70)
    print("DEMO 2: Code generation with reflection")
    print("-" * 70)
    print("Task: 'Write a Python function to check if a number is prime'\n")

    def generate_code(prompt: str) -> str:
        return llm_call(prompt, system="You are a Python expert. Write clean, correct code.", temperature=0.3, model=detected_model)

    criteria_code = ["correctness", "efficiency", "readability"]
    code_result, code_eval = reflection_loop(
        original_prompt="Write a Python function to check if a number is prime. Include docstring and type hints.",
        generation_func=generate_code,
        criteria=criteria_code,
        max_iterations=5,
        model=detected_model,
    )

    print(f"\n{'='*70}")
    print("FINAL CODE:")
    print("=" * 70)
    print(code_result)
    print("code_eval", code_eval)

    # --- DEMO 3: Writing with reflection ---
    print("\n" + "-" * 70)
    print("DEMO 3: Professional email writing with reflection")
    print("-" * 70)
    print("Task: 'Write a professional email about a project delay'\n")

    def generate_email(prompt: str) -> str:
        return llm_call(prompt, system="You are a professional business writer.", temperature=0.5, model=detected_model)

    criteria_email = ["professionalism", "Saas", "theme"]
    email_result, email_eval = reflection_loop(
        original_prompt="Write a professional landing page in html use tailwind cnd and html give me simple page make sure to add header section and search bar and feature section and footer, use light and dark theme, use hover, add CTA buttons use animations and fully responsive",
        generation_func=generate_email,
        criteria=criteria_email,
        max_iterations=5,
        model=detected_model,
    )

    print(f"\n{'='*70}")
    print("FINAL EMAIL:")
    print("=" * 70)
    print(email_result)
    print("email_eval", email_eval)

    print("\n" + "=" * 70)
    print("Key Takeaway:")
    print("  - Reflection = LLM evaluates and improves its own output")
    print("  - Loop: Generate -> Critique -> Refine -> repeat")
    print("  - LangChain: ReflectionChain, RefineChain")
    print("  - LangSmith: Tuned Evaluators, Engine auto-refinement")
    print("=" * 70)


if __name__ == "__main__":
    main()
