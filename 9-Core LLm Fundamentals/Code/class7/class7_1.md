# The Inference Parameter

Prompt Engineering (the 6 Pillars) is how you talk to the "brain" of the model. Inference Parameters are how you control the "engine" running that brain.

---

### The Inference Parameter Hierarchy Tree

- **Category 1: Core Output Control (Must-Change & Practice)**
- `temperature`
- `max_completion_tokens`

- **Category 2: Advanced Tuning (Practice for Specific Use Cases)**
- `stop`
- `reasoning_effort`
- `top_p`

- **Category 3: System Architecture (Theoretical for you right now)**
- `stream`

Let's break them down from scratch to advanced, starting with the ones you must learn to manipulate.

---

### Category 1: Core Output Control (Must-Change)

These are the industry standards. You will change these daily depending on what you are building.

#### 1. `temperature` (The Creativity Dial)

- **What it is:** A number between `0.0` and `2.0` (though usually kept between `0.0` and `1.0`) that controls the randomness of the model's token selection.
- **How it works:** A low temperature (`0.0`) forces the model to always pick the most mathematically probable next word. It becomes highly predictable, robotic, and focused. A high temperature (`0.8+`) allows the model to take risks and pick less probable words, making it creative.
- **Industry Use Case:**
- If you are doing **Pillar 5 (Output Constraints)** and want perfect JSON data extraction, you set `temperature=0.0`. You want zero creativity.
- If you are building an AI marketing copywriter, you set `temperature=0.8` so it doesn't sound repetitive.

#### 2. `max_completion_tokens` (The Safety Brake)

- **What it is:** A hard limit on the number of tokens (roughly fragments of words) the AI is allowed to generate in its response.
- **How it works:** This does not make the AI summarize or write a shorter essay. It simply cuts the AI off abruptly like a guillotine the moment the limit is reached, even if it is in the middle of a sentence.
- **Industry Use Case:** You primarily use this to manage costs and prevent runaway infinite loops. If you expect a 50-word answer, you might set the limit to `150`. If the AI hallucinates and tries to write a 10,000-word book, the API forcibly stops it, saving your budget.

---

### Category 2: Advanced Tuning

You only change these when you have a very specific architectural need.

#### 3. `stop` (Stop Sequences)

- **What it is:** You can provide a specific word or character (e.g., `["</output>", "User:"]`). If the AI generates that exact string, it immediately stops writing.
- **Industry Use Case:** Remember **Pillar 2 (Delimiters)**? If you tell the AI to output its final answer in `<final_answer>` tags, you can pass `stop=["</final_answer>"]` in your code. This guarantees the AI halts generation the exact second the XML tag closes, preventing it from adding conversational filler afterward. _Default is usually `None`._

#### 4. `reasoning_effort` (The Thinking Clock)

- **What it is:** A relatively new parameter designed specifically for "reasoning models" (like the `gpt-oss-120b`).
- **How it works:** It controls how many internal "chain-of-thought" tokens the model generates before giving you the final answer. Values typically include "low", "medium", "high", or "none".
- **Industry Use Case:**
- Use "high" for deep explanations, problem-solving, or complex math logic.
- Use "low" or "none" for simple, quick replies where you want to minimize latency (wait time) and save money on tokens.

#### 5. `top_p` (Nucleus Sampling)

- **What it is:** Another way to control randomness, operating on cumulative probability rather than directly tweaking the distribution like temperature.
- **Industry Rule:** **Never change `temperature` AND `top_p` at the same time.** The industry standard is to leave `top_p` at `1.0` (default) and only adjust `temperature`. You can safely leave this alone for now.

---

### Category 3: System Architecture (Theoretical)

#### 6. `stream` (The Typewriter Effect)

- **What it is:** A boolean (`True` or `False`). It does not change the AI's intelligence, prompt accuracy, or output text. It changes how the Python API receives the data over the network.
- **How it works:**
- `stream=False`: The API waits until the entire response is generated (which might take 10 seconds), and then sends the whole block of text at once.
- `stream=True`: The API sends the text chunk-by-chunk (letter-by-letter) as it is generated.

- **Industry Use Case:** This is purely for User Experience (UX). When you use ChatGPT, you see the text appearing word-by-word. That is `stream=True`. It prevents the user from staring at a loading spinner for 10 seconds. You test this in your Python code, not for prompt engineering.

---

### Your Practical Mini-Lab (Playground Challenge)

Head to the Groq Playground. You will find the sliders for these parameters on the right side.

**The "Temperature & Constraint" Test:**

1. **Set Up:** Write a System Prompt (Pillar 1) that says: "You are a creative writer. Write a short poem about a server crashing."
2. **Test 1:** Set the `temperature` slider to `0.0` (or as close to 0 as it allows). Click submit. Read the poem. Click submit two more times. Notice how the poem is almost identical every time.
3. **Test 2:** Set the `temperature` slider to `1.5` (or near the maximum). Click submit a few times. Notice how the vocabulary becomes wildly different, and the model might even start making spelling errors or hallucinating because it is forced to be "too creative."
4. **Test 3:** Set `max_completion_tokens` to `15`. Run the prompt again. Watch how the model gets its sentence chopped in half.
