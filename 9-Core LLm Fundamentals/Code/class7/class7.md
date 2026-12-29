# Understanding **Inference parameters**

## How an LLM "Thinks"

Before touching a parameter, you must know this one concept: **An LLM does not generate words; it generates a list of probabilities.**
If you type _"The sky is"_, the LLM's raw math output (called _logits_) looks like this:

- _blue_ (80% probability)
- _clear_ (15% probability)
- _falling_ (4% probability)
- _green_ (1% probability)

Inference parameters are the mathematical rules you set to tell the LLM _how_ to pick from that list.

---

## Category 1: The Creativity & Randomness Dials

These parameters change the shape of that probability list. You usually only tweak **one** of these at a time.

### 1. Temperature (The Creativity Slider)

- **The Concept:** It scales the probabilities. A Temperature of `0.0` tells the model to always be greedy and pick the #1 highest probability word (e.g., "blue"). A high temperature (like `1.5`) flattens the list, making "blue" and "green" almost equally likely to be picked.
- **Practical Use:**
- Use `0.0` to `0.3` for coding, data extraction (JSON), and math.
- Use `0.5` to `0.7` for chatbots and email writing.
- Use `1.0+` for brainstorming or creative writing.

### 2. Top-P (Nucleus Sampling)

- **The Concept:** Instead of changing the math, Top-P acts as a bouncer at a club based on percentages. If you set Top-P to `0.90`, the model adds up the top words until their combined probabilities hit 90%. It deletes the remaining 10% (the weird words) so they can never be chosen.
- **Practical Use:** This is the industry standard for safe creativity. You leave Temperature high, but use Top-P `0.9` to ensure the model is creative but never hallucinates absolute garbage.

### 3. Top-K

- **The Concept:** A hard numerical limit. If you set Top-K to `50`, the model looks at the top 50 words and immediately deletes word #51 through #100,000.
- **Practical Use:** Rarely used by itself in 2026, but often used alongside Top-P as a failsafe to guarantee the model never searches too far down the list.

### 4. Min-P (The 2026 Standard)

- **The Concept:** A smarter version of Top-P. Min-P sets a threshold based on the _top word_. If the top word ("blue") has a 80% chance, and you set Min-P to `0.1` (10%), the model will drop any word that doesn't have at least an 8% chance (10% of 80%).
- **Practical Use:** Extremely popular in modern open-source models (like Llama 3.3) because it adapts dynamically. If the model is very confident, it restricts choices; if it is confused, it broadens them.

---

## Category 2: The Redundancy Controllers

Sometimes LLMs get stuck in a "loop," repeating the same sentence forever. These parameters fix that.

### 5. Frequency Penalty

- **The Concept:** It punishes words based on _how many times_ they have already been said. If the model uses the word "synergy" five times, the math makes it very hard for the model to say "synergy" a sixth time.
- **Practical Use:** Use this when generating long essays or blog posts so the AI's vocabulary feels naturally diverse.

### 6. Presence Penalty

- **The Concept:** It punishes a word if it has been said _at all_ (even just once).
- **Practical Use:** Use this for brainstorming. If you ask an LLM for "10 marketing ideas," a high presence penalty forces the model to jump to completely new concepts for every bullet point instead of sticking to the same theme.

---

## Category 3: The Hard Constraints

These parameters protect your application from breaking or costing too much money.

### 7. Max Tokens (or Max Completion Tokens)

- **The Concept:** A strict kill-switch. A token is roughly ¾ of a word. If you set `max_tokens=150`, the model will physically stop generating text after ~100 words, even if it is in the middle of a sentence.
- **Practical Use:** Mandatory in production. If a user tries to trick your AI into writing a 5,000-page book to drain your API budget, this stops them.

### 8. Stop Sequences

- **The Concept:** You give the model a specific string of characters (like `###` or `USER:`). The moment the model is about to generate those characters, it stops and returns the output.
- **Practical Use:** Vital for AI Agents and Tool Calling. You use stop sequences to force the LLM to stop talking and hand control back to your Python code.

---

## Category 4: The 2026 Advanced Parameters

These are the cutting-edge settings that interviewers will ask about to see if your knowledge is up-to-date.

### 9. Reasoning Effort (For o1, o3, and R1 models)

- **The Concept:** Traditional models (like GPT-4o) just start talking. New "Reasoning" models (like DeepSeek-R1 or OpenAI o3) pause to "think" on a hidden scratchpad first. The `reasoning_effort` parameter allows you to give the model a budget (low, medium, high) for how many tokens it is allowed to use while thinking.
- **Practical Use:** For a simple regex code fix, set it to "low" to save time. For a complex system architecture problem, set it to "high" to force the model to verify its own logic deeply before answering.

### 10. Seed

- **The Concept:** LLMs are inherently random. If you set `seed=12345` alongside `temperature=0.0`, you force the model to use the exact same random mathematical starting point every time.
- **Practical Use:** You use this during unit testing. It guarantees that the LLM will output the exact same string of text every time you run your automated tests.

---

### Your Practical Workflow

To master these, go to the Groq or Google AI Studio Playground right now.

1. **Test 1:** Write a prompt asking for a creative story. Turn **Temperature** to `1.5` and **Top-P** to `1.0`. Watch it output absolute nonsense.
2. **Test 2:** Keep Temperature at `1.5`, but lower **Top-P** to `0.5`. You will see the story suddenly become coherent again, because Top-P is acting like a safety net.
3. **Test 3:** Ask for a list of ideas. Turn the **Presence Penalty** to `2.0` (the maximum). Notice how jarringly different each idea is.
