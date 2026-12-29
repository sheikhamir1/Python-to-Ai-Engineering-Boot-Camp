# What is Chain-of-Thought Prompting (CoT)

### What is Chain-of-Thought (CoT)?

Chain-of-Thought is a prompting technique where you force the AI to break down a complex problem into intermediate logical steps before giving the final answer.

Instead of jumping straight from the Question (Q) to the Answer (A), you force the model to create a Reasoning path (R). So, Q -> A becomes Q -> R -> A.

**The Real-World Analogy:**
Imagine asking a junior developer, "Is this 500-line Python script secure?"
If they just glance at it and say "Yes," you won't trust them. You want them to "show their work." You want them to say: "First, I checked the database connection... then I looked at the user inputs to check for SQL injection... then I checked the authentication... Therefore, it is secure."

When GenAI models try to guess a complex answer immediately, they often hallucinate (make things up). When they are forced to write out their reasoning step-by-step, their accuracy on math, coding, and logic tasks increases dramatically.

---

### Scratch to Advanced: How We Use Them

#### 1. The Beginner Level (Zero-Shot CoT)

The easiest way to implement CoT is to simply add a specific phrase to the end of your prompt. Research has shown that just adding four words can massively improve performance on logic puzzles.

> **Prompt:** A farmer has 15 sheep. All but 8 die. How many are left? **Think step-by-step.**

By adding "Think step-by-step," the model generates a paragraph of reasoning before spitting out a number. It realizes the trick in the wording and correctly concludes the answer is 8, instead of doing 15-8=7.

#### 2. The Intermediate Level (Few-Shot CoT)

Instead of just saying "think step-by-step," you use Pillar 3 (Few-Shot) to _show_ the model how you want it to reason.

> **System Prompt:** You are a math solver.
> Example Question: Roger has 5 tennis balls. He buys 2 more cans of tennis balls. Each can has 3 tennis balls. How many tennis balls does he have now?
> Example Reasoning: Roger started with 5 balls. 2 cans of 3 tennis balls each is 6 tennis balls. 5 + 6 = 11.
> Example Answer: 11
> Now solve the user's question.

#### 3. The Advanced Level (The Industry Standard: CoT with Delimiters)

In production, we need the model to think deeply, but our Python backend usually only wants the final answer. If the model outputs a huge paragraph of reasoning _and_ the answer, it breaks our JSON parsers.

We solve this using Pillar 2 (Delimiters). We tell the model to put its reasoning in a "scratchpad" and its final answer in a specific tag.

> **System Prompt:**
> You are an expert data analyst. You will be given a complex business problem.
>
> 1. You must first plan your solution step-by-step inside `<scratchpad>` tags.
> 2. Once you have reached a logical conclusion in your scratchpad, output ONLY the final numerical answer inside `<final_answer>` tags.
>
> **User:** If Q1 revenue was $50k, and it grows 10% every quarter, what is the total revenue for the whole year?

**The Output will look like this:**

```xml
<scratchpad>
Q1 = $50,000
Q2 = Q1 * 1.10 = $55,000
Q3 = Q2 * 1.10 = $60,500
Q4 = Q3 * 1.10 = $66,550
Total = 50000 + 55000 + 60500 + 66550 = $232,050
</scratchpad>
<final_answer>
232050
</final_answer>

```

Your Python backend can now easily parse the text, ignore the `<scratchpad>`, and extract the clean number from `<final_answer>`.

---

### Industry Use Case: Agentic Routing & Coding Assistants

When building complex GenAI applications, CoT is used for **Routing**.

Imagine a customer service bot that can either: A) Reset a password, B) Track an order, or C) Escalate to a human.

If a user writes a confusing, multi-part message, an AI acting without CoT might guess the wrong action.
In the industry, we use a CoT System Prompt: _"Analyze the user's email step-by-step in `<thought>` tags to determine their primary goal. Then output the route ('A', 'B', or 'C')."_

By forcing the model to articulate its logic first, the routing accuracy skyrockets.

---

### Your Test Challenges (Playground Mini-Labs)

#### Level 1: Easy (The Zero-Shot Trigger)

- **Goal:** See the difference "Think step-by-step" makes.
- **Prompt 1:** "Sally (a girl) has 3 brothers. Each brother has 2 sisters. How many sisters does Sally have?"
- **Prompt 2:** "Sally (a girl) has 3 brothers. Each brother has 2 sisters. How many sisters does Sally have? **Let's think step-by-step.**"
- **Pass Criteria:** Observe how the first prompt might rush to a wrong answer, while the second forces the logic (If each brother has 2 sisters, and Sally is one of them, the other must be Sally's one sister. Sally has 1 sister).

#### Level 2: Medium (The Scratchpad)

- **Goal:** Force the model to show its work, but isolate the final answer.
- **System Prompt:** "You are a logic puzzle solver. You must reason through the problem inside `<thinking>` tags. You must output your final answer as a single word inside `<answer>` tags."
- **User Prompt:** "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?"
- **Pass Criteria:** The model correctly calculates the ball costs 5 cents (not 10 cents), and formats it exactly as requested.

#### Level 3: Hard (The CoT Logic Test - From your Roadmap)

- **Goal:** Apply Few-Shot CoT to a complex, multi-step scenario.
- **System Prompt:** Create a prompt that analyzes a user's grocery list and calculates if they are under a $20 budget. Provide **one Few-Shot example** that includes both the reasoning (adding the prices) and the final output (Yes/No).
- **User Prompt:** "I need milk ($3), eggs ($4), two loaves of bread ($2 each), and a steak ($10)."
- **Pass Criteria:** The model must use your Few-Shot structure to write out the math first, realize the total is $21, and output "No".
