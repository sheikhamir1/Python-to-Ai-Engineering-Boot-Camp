# What Is Task Decomposition

You have reached Pillar 6: Task Decomposition. This is where you graduate from "writing good prompts" to **"building AI Systems"** (Agentic AI).

Task Decomposition is the master pillar. It doesn't just connect to Pillars 1-5; it dictates _when_ and _where_ you use them.

---

### What is Task Decomposition (Planning)?

Task Decomposition is the process of breaking one massive, complex user request down into smaller, sequential steps, and using the AI to solve each step one at a time.

Instead of writing one giant "Megaprompt" and hoping the AI can handle 14 different instructions simultaneously, you chain multiple, focused prompts together. The output of Step 1 becomes the input for Step 2.

**The Real-World Analogy:**
Imagine you need a house built.

- **The Megaprompt Approach:** You hire one guy, give him the blueprints, electrical wiring diagrams, plumbing schematics, and paint colors all at once, and say, "Build it." He will probably mess up the foundation because he's worrying about the paint.
- **The Decomposition Approach:** You hire a General Contractor (a planner). The contractor breaks the job down. Step 1: Dig the foundation. Step 2: Build the frame. Step 3: Do the plumbing.

Task Decomposition is turning your Python backend into the General Contractor.

---

### Scratch to Advanced: How We Use Them

#### 1. The Beginner Level (The Megaprompt Trap)

Beginners try to do everything in one API call.

> **The Giant Prompt:**
> "Read this 10-page legal contract. Summarize the key risks. Then translate the summary to Spanish. Then extract all the dates mentioned in the original contract and format them as JSON. Oh, and ensure the tone is professional."

The model will likely fail. It might summarize well, but forget the JSON format, or translate the dates instead of the summary. The "cognitive load" is too high.

#### 2. The Intermediate Level (Manual Chaining)

You realize the Megaprompt is failing, so you break it into three separate API calls in your Python code.

- **API Call 1:** "Summarize this contract." -> _Save output to a variable `summary`._
- **API Call 2:** "Translate this text (`summary`) to Spanish." -> _Save output to `spanish_summary`._
- **API Call 3 (Using Output Constraints & Delimiters):** "Extract dates from this contract (`original_text`) into JSON."

This is much more reliable. Each prompt is simple, focused, and highly effective.

#### 3. The Advanced Level (Agentic AI / LangGraph)

In the industry, we don't always know _what_ steps are needed ahead of time. So, we use an AI model (the "Router" or "Planner") to figure out the steps dynamically.

> **System Prompt (The Planner):** You are an AI project manager. The user will ask for a complex task. Break the task down into a numbered list of sub-tasks required to complete it. Do not execute the tasks, just output the plan.

Once the AI generates the plan, your Python backend loops through those steps, executing them one by one. This is the foundation of Agentic frameworks like LangChain, LangGraph, and AutoGPT.

### Industry Use Case: The Full-Stack Customer Support Agent

Let’s look at a real-world scenario you might build as a full-stack developer. A user submits a support ticket:

> "My bill is too high this month, and also I want to update my shipping address."

If you send this to a single AI prompt, it might get confused about which system to access. We decompose it:

1. **Step 1 (The Router API Call):**

- _System:_ "Identify the intents in the user's message. Output JSON."
- _Output:_ `{"intents": ["billing_inquiry", "update_address"]}`

2. **Step 2 (The Python Logic):**

- Your backend reads the JSON. It sees two tasks. It splits them.

3. **Step 3A (Billing Agent API Call):**

- _System:_ "You are a billing specialist. Look at the database context and explain the bill."

4. **Step 3B (Address Agent API Call):**

- _System:_ "You are a logistics agent. Extract the new address and format it for the database."

5. **Step 4 (The Synthesizer API Call):**

- _System:_ "Combine the responses from the Billing and Address agents into one polite email for the customer."

By breaking it down, every piece of the pipeline uses a specific Persona (Pillar 1), Delimiters (Pillar 2), and Constraints (Pillar 5) tailored _exactly_ to that one specific job.

---

### Your Test Challenges (Playground Mini-Labs)

Because you are doing this in a Playground UI (and not in Python yet), you will simulate Task Decomposition by manually acting as the "Backend" and running consecutive prompts.

#### Level 1: Easy (The Split)

- **Goal:** Prove that two simple prompts are better than one Megaprompt.
- **The Task:** You have a messy paragraph about three different cars. You need a JSON list of the car names, and a Spanish translation of the paragraph.
- **The Challenge:** Try to do it in one prompt. Notice if it struggles. Then, do it in two separate prompts (one for JSON, one for translation) and observe how much cleaner the JSON output is.

#### Level 2: Medium (The Planner Simulation)

- **Goal:** Use the AI purely for planning, not execution.
- **System Prompt:** "You are a planning agent. Break down the user's goal into exactly 3 sequential sub-tasks. Output ONLY the 3 numbered steps. Do not attempt to solve the goal."
- **User Prompt:** "I want to write a Python script that scrapes a website and saves the data to MongoDB."
- **Pass Criteria:** The model outputs a clean, 3-step logical plan without writing a single line of Python code.

#### Level 3: Hard (The Agentic Chain)

- **Goal:** Simulate a complete Agentic workflow in your playground by chaining outputs manually.
- **Step 1:** Write a prompt to summarize a short news article (find one online). Copy the AI's output.
- **Step 2 (Start a NEW chat session):** Write a strict Output Constraint prompt (Pillar 5) to extract the _names of people_ from the summary you just copied.
- **Pass Criteria:** You successfully complete a complex task (Summarize -> Extract Data) using two distinct, highly optimized personas, simulating how a Python backend would pass data between them.

---

### Congratulations.

You have completed the foundational 6-Pillar Roadmap of Prompt Engineering. You now know how to set boundaries (1), pass data safely (2), train by example (3), force logical reasoning (4), mandate data structures (5), and architect complex systems (6).

You are no longer just "chatting" with an AI; you are programming it.
