# What Is Output Constraints & Negative Prompting

This is the pillar that bridges the gap between a "cool AI chat experiment" and a "stable, production-ready full-stack application."

Pillar 5 works hand-in-hand with everything we've learned. You will use **Output Constraints** inside your **System Prompt** (Pillar 1), often referencing your **Delimiters** (Pillar 2), and combining them with **Few-Shot Examples** (Pillar 3).

---

### What are Output Constraints & Negative Prompting?

AI models are fine-tuned by their creators to be polite, helpful, chatty assistants. If you ask an AI for a list of names, it naturally wants to say, _"Sure! I would be happy to help you with that. Here is your list of names:"_

**Output Constraints** are the strict rules you apply to force the model to output data in a specific, machine-readable format (like JSON, CSV, or plain text).
**Negative Prompting** is the act of explicitly telling the model what it is **NOT** allowed to do, say, or include.

**The Real-World Analogy:**
Imagine ordering food at a very enthusiastic restaurant.

- **Without Constraints:** You say, "I want a burger." The waiter brings a burger, fries, a salad, and sings you a song.
- **With Output Constraints & Negative Prompting:** You say, "I want a burger. Put it in a cardboard to-go box. **Do not** add fries. **Do not** talk to me. **Do not** sing."

You strip away the "experience" to get exactly what your system needs.

---

### Scratch to Advanced: How We Use Them

#### 1. The Beginner Level (The Hopeful Request)

Beginners just ask for the format and hope the AI complies.

> **Prompt:** Extract the user's name from this text and give it to me in JSON.

**The Result:**

```json
Sure, here is the extracted data in JSON format:
{
  "name": "Alice"
}
Hope this helps!

```

If you pass this exact string into a `JSON.parse()` function in your frontend, or try to insert it directly into a database, your app will crash.

#### 2. The Intermediate Level (Negative Prompting)

You start explicitly forbidding the chatty behavior.

> **System Prompt:** Extract the user's name and format it as JSON. **Do not include any conversational filler.** **Do not explain your reasoning.** **Output ONLY valid JSON.**

This usually works, but sometimes the AI will still wrap the JSON in Markdown code blocks (like `json ... `), which can still break strict parsers.

#### 3. The Advanced Level (The Iron-Clad Schema)

In the industry, we leave no room for interpretation. We combine Negative Prompting with a strict structural schema.

> **System Prompt:**
> You are a data extraction pipeline. Extract the user's name and age.
> CONSTRAINTS:
>
> - You MUST output valid JSON.
> - NEVER wrap the JSON in Markdown formatting (no backticks).
> - NEVER output conversational text before or after the JSON.
> - If data is missing, use `null`.
>
> SCHEMA:
> {"name": , "age": }

### Industry Use Case: Automated Database Insertion

Let's say you are building a Python backend that extracts information from uploaded PDF resumes and saves them directly into a **MongoDB** database.

MongoDB expects a clean, well-formatted JSON-like document (BSON/dictionary). If your AI extraction step outputs _"Here is the candidate's info: {"name": "Bob", "skills": ["Python"]}..."_, your Python script (`db.collection.insert_one(ai_output)`) will throw a massive error.

By using advanced Output Constraints and Negative Prompting, you guarantee that the API returns a pure, clean string like `{"name": "Bob", "skills": ["Python"]}` that Python can instantly convert to a dictionary and push straight into your MongoDB collection without human intervention.

---

### Your Test Challenges (Playground Mini-Labs)

Head to your playground. Let's see if you can silence the AI's personality completely.

#### Level 1: Easy (Silence the Assistant)

- **Goal:** Get a single word out of the model, and absolutely nothing else.
- **System Prompt:** "You categorize text as either POSITIVE or NEGATIVE. [Insert your negative prompts here to stop it from talking]."
- **User Prompt:** "I had a wonderful time at the park today."
- **Pass Criteria:** The model outputs `POSITIVE`. If it outputs `The sentiment is POSITIVE` or `POSITIVE.`, you failed.

#### Level 2: Medium (The Markdown Ban)

- **Goal:** Force the model to output Python code, but _without_ the helpful Markdown code blocks (```python).
- **System Prompt:** "Write a Python function that adds two numbers. [Insert constraints to ban markdown, backticks, and explanations]."
- **User Prompt:** "Write the add function."
- **Pass Criteria:** The output must be raw, unformatted text starting exactly with `def add(a, b):`. No backticks, no "Here is your code".

#### Level 3: Hard (The Clean Data Challenge - From your Roadmap)

- **Goal:** Combine Few-Shot, Delimiters, and Negative Prompting to get bulletproof JSON.
- **System Prompt:** Write a prompt that extracts "Company Name" and "Revenue" from a text snippet into a JSON format. Use Negative Prompting to ensure no markdown backticks and no conversational filler are used. Provide one Few-Shot example inside delimiters.
- **User Prompt:** "Acme Corp had a fantastic year, bringing in over $4.5 million in revenue."
- **Pass Criteria:** The output is exactly `{"Company Name": "Acme Corp", "Revenue": "$4.5 million"}`. You should be able to copy-paste the output directly into a JSON validator and have it pass instantly.
