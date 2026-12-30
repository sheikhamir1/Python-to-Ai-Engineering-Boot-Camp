## Step 1: Foundation (no Dependencies)

1. src/state/schemas.py — Define ResearchState TypedDict with all fields. This is the contract everything else uses.

2. src/utils/logger.py — Logging + token tracker. Used by all nodes.

3. src/utils/checkpoint.py — Save/load/list checkpoints. Used by all nodes.

## Step 2: LLM Infrastucture

4. src/agents/factory.py — Model factory (Gemini primary/secondary, temperature, max_tokens). Needs GEMINI_API_KEY, GEMINI_PRIMARY_MODEL, GEMINI_SECONDARY_MODEL from env.

5. src/graph/nodes/utils.py — \_llm_with_fallback() wraps factory with retry, error classification, logging. Needs get_llm() from factory.

6. src/prompts/research_prompts.py — All system/user prompts. No code dependencies, just strings.
