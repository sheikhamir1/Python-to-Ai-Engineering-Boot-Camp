# What Is **Few-Shot Prompting**

### What is Few-Shot Prompting? (The Basics)

"Few-Shot Prompting" (also known as In-Context Learning) simply means giving the AI a few examples of the exact input you expect to receive and the exact output you want it to generate, right inside the prompt itself.

- **Zero-Shot Prompting:** Asking the AI to do a task with no examples. (e.g., "Translate 'hello' to French.")
- **One-Shot Prompting:** Giving the AI exactly one example before asking it to perform the task.
- **Few-Shot Prompting:** Giving the AI 2 to 5 examples before asking it to perform the task.

**The Real-World Analogy:**
Imagine you hire a new junior developer. You want them to document Python functions in a very specific, quirky way.

- **Zero-Shot:** You give them a rulebook (System Prompt) that says, "Document functions using bullet points for parameters and a bold sentence for the return type." They might get it right, but they'll probably mess up the formatting slightly.
- **Few-Shot:** You say, "Here are three examples of how I documented functions yesterday. Do exactly this." They will instantly copy your pattern perfectly without needing a massive rulebook.

### Scratch to Advanced: How We Use Them

#### 1. The Beginner Level (Zero-Shot)

You rely entirely on the model's pre-trained knowledge and try to explain what you want using words.

> **System Prompt:** You are a sentiment analyzer. Analyze the text and output a JSON object with two keys: "sentiment" (positive, negative, or neutral) and "confidence" (a number between 0 and 1). Do not output any conversational filler.

This _might_ work on advanced models like GPT-4, but smaller models (like open-source ones you might run locally) will often struggle, forget the JSON format, or add "Here is the JSON you requested!"

#### 2. The Intermediate Level (One-Shot)

You provide one example to anchor the format.

> **System Prompt:** You are a sentiment analyzer.
> Example Input: I love this new phone!
> Example Output: {"sentiment": "positive", "confidence": 0.98}
> Now, analyze the user's input.

This is much better, but what if the user submits a neutral sentence? The AI only saw a positive example, so it might hallucinate how to format a neutral response.

#### 3. The Advanced Level (Few-Shot with Delimiters)

In the industry, we combine everything. We use delimiters to strictly separate the examples, and we provide contrasting examples so the model understands the boundaries of the logic.

> **System Prompt:** You are a sentiment analyzer. Analyze the text provided in `<input>` tags. Output ONLY valid JSON inside `<output>` tags. Follow these examples exactly.
> `<example_1>`
> `<input>` The battery life is terrible. `</input>`
> `<output>` {"sentiment": "negative", "confidence": 0.95} `</output>`
> `</example_1>`
> `<example_2>`
> `<input>` It arrived yesterday. `</input>`
> `<output>` {"sentiment": "neutral", "confidence": 0.80} `</output>`
> `</example_2>`
> `<example_3>`
> `<input>` Best purchase ever! `</input>`
> `<output>` {"sentiment": "positive", "confidence": 0.99} `</output>`
> `</example_3>`

### Industry Use Case: Formatting for Code Pipelines

In software engineering, GenAI is rarely the final step. Usually, you are taking the AI's output and feeding it into a Python script, a database (like MongoDB), or an API.

If your Python script expects a dictionary, but the AI outputs a string that says, _"Sure, here is the data: {'key': 'value'}"_, your Python code will crash with a JSON decoding error.

**Few-shot prompting is the most reliable way to force an AI to output structured data (like JSON or CSV) without conversational filler.** Instead of writing a complex paragraph of rules explaining _how_ to format JSON, you just show it three perfect JSON examples. The model will mimic the pattern flawlessly.

---

### Your Test Challenges (Playground Mini-Labs)

Go to your playground. We will use all three pillars here.

#### Level 1: Easy (The Pattern Matcher)

- **Goal:** Teach the model a new, made-up language pattern using examples.
- **System Prompt:** "Translate English words into 'Bloop-Speak'. Bloop-Speak means you reverse the word and add 'bloop' to the end."
- Example: Apple -> elppabloop
- Example: Dog -> godbloop

- **User Prompt:** "Computer"
- **Pass Criteria:** The model outputs "retupmocbloop".

#### Level 2: Medium (The Formatting Enforcer)

- **Goal:** Force the model to output _only_ a specific CSV format, with no chatting.
- **System Prompt:** You are a data extraction tool. Extract the Name and Age from the text.
- Include two examples in your system prompt showing a messy sentence turning into a clean CSV format (e.g., `Name,Age`).
- Use delimiters to separate your examples.

- **User Prompt:** "My uncle Bob is turning 52 next week."
- **Pass Criteria:** The model's entire response is exactly: `Bob,52`. If it says "Sure, here is the data: Bob,52", you failed.

#### Level 3: Hard (The Few-Shot Formatting Challenge - From your Roadmap)

- **Goal:** Extract multiple data points into JSON using examples, handling edge cases.
- **System Prompt:** Write a system prompt that extracts "Sentiment" and "Urgency" (High, Medium, Low) from customer support emails. Provide 2-3 examples (using `<example>` tags) of different emails mapping to JSON.
- **User Prompt:** "I've been locked out of my account for three days and I am losing my mind! Fix this NOW!"
- **Pass Criteria:** The model outputs perfect JSON (e.g., `{"Sentiment": "Angry", "Urgency": "High"}`) and absolutely nothing else. Your Python code should be able to parse it instantly.
