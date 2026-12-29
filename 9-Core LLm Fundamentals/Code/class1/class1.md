# Introduction To **Large Language Model (LLM)**

When you type "I am going to the...", your phone guesses "store" based on the texts you've sent in the past. An LLM does the exact same thing, but instead of just reading your text messages, it has read almost every book, article, code repository, and website on the internet. Because it has read so much, it doesn't just guess the next word; it has learned the underlying patterns of human logic, coding, translation, and reasoning.

While they seem like they are "thinking," they are fundamentally calculating the highest-probability next word based on massive amounts of data. However, as these models have evolved up to 2026, the ways they are built and how they "think" have branched out significantly.

---

## 1. The Architecture Family Tree

Almost every modern LLM is built on a specific software architecture called the **Transformer**. Invented by Google in 2017, the Transformer allowed AI to read a whole sentence at once (rather than word-by-word), letting it understand context far better than older models.

The Transformer family tree splits into three main branches:

- **Encoder-Only (The "Readers"):** These models read the entire input text to understand the deep context of the words. They are great at classifying text, finding emotions, or searching for answers.
- _Famous Example:_ Google's BERT (2018).

- **Encoder-Decoder (The "Translators"):** These use an encoder to read the input and a decoder to write an output. They are perfect for tasks where you take one block of text and turn it into another, like translating English to French or summarizing a long book.
- _Famous Example:_ Google's T5 (2019).

- **Decoder-Only (The "Storytellers"):** This is the architecture used by almost all modern chatbots today. They take a prompt and simply focus on generating the next word over and over again. Because they proved so easy to scale up, this branch took over the industry.
- _Famous Examples:_ OpenAI's GPT family, Meta's LLaMA, Anthropic's Claude.

---

## 2. The Complete Evolution (2017–2026)

- 2017: The Big Bang
  Google Brain publishes the paper "Attention Is All You Need," introducing the Transformer architecture. This replaces older, slower models (like RNNs) and makes it possible to train AI on massive amounts of data.

- 2018 - 2019: The First Ancestors
  Google releases BERT (Encoder) to understand search queries better. Soon after, OpenAI releases GPT-1 and GPT-2 (Decoders), proving that if you just ask a model to predict the next word on enough data, it starts to understand grammar and logic.

- 2020 - 2022: The Scaling Era
  OpenAI releases GPT-3, proving that making the model massively larger (175 billion parameters) unlocks "emergent abilities" like basic coding and translation. In late 2022, ChatGPT (GPT-3.5) is released, bringing LLMs to the general public.

- 2023: The Open-Source Explosion
  Meta leaks and then officially releases the LLaMA model, allowing anyone to run a powerful LLM on their own computer. The French company Mistral popularizes "Mixture of Experts" (MoE), a highly efficient architecture trick.

- 2024: The Multimodal Era
  Models stop being just text. OpenAI releases GPT-4o, and Google releases Gemini 1.5, which can seamlessly look at images, listen to audio, watch videos, and write code.

- 2025 - 2026: The Reasoning & Agent Era
  The industry shifts from models that answer instantly to **Reasoning Models** (like OpenAI's o-series and DeepSeek-R1) that "think" and self-correct on a hidden scratchpad before replying. We also see the rise of models acting as autonomous software agents (like Mistral's Devstral and Meta's Llama 4 Behemoth).

---

## 3. How We Classify LLMs Today

Not all LLMs are the same. If you look at an AI model today, you can classify it based on four major categories:

### A. By Modality (What they can sense)

- **Text-to-Text Models:** The classic LLM. You type text in, you get text out.
- **Vision-Language Models (VLM):** These can accept both text and images. You can upload a photo of your fridge and ask it for recipe ideas.
- **Omnimodels (Native Multimodal):** Models like GPT-4o or Gemini 2.0. They don't translate audio to text first; they process audio, video, images, and text natively all at once. You can talk to them and they hear your tone of voice.

### B. By Density (How their "brain" is structured)

- **Dense Models:** Every time you ask a question, the entire model activates. This requires a lot of computing power. (e.g., Llama 3 70B).
- **Mixture of Experts (MoE):** The model is chopped up into mini "experts" (like a coding expert, a French expert, a math expert). If you ask a math question, a "router" only wakes up the math experts. This makes the model incredibly fast and cheap to run, which is why models like DeepSeek-V3 and Mistral Large 3 use it.

### C. By Training Stage (How they behave)

- **Base Models:** Raw models fresh out of training. They only predict the next word and are not helpful chatbots yet.
- **Instruction-Tuned Models:** Base models trained on Q&A examples so they learn to act like helpful, polite assistants (System 1, instant responses).
- **Reasoning Models (LRMs):** The massive breakthrough of 2025/2026. These models are trained using reinforcement learning to break complex problems into steps. They take 10-30 seconds to "think" before answering, drastically reducing hallucinations in math and coding.

### D. By Size

- **Small Language Models (SLMs):** Tiny models meant to run directly on your phone or laptop without internet (e.g., Microsoft Phi, Google Gemma, Ministral).
- **Frontier Models:** Massive models running in giant server farms that push the boundaries of human knowledge (e.g., Claude 3.5 Opus, Llama 4).

---

## 4. The Major Builders (The 2026 Landscape)

Today, a handful of major companies build foundation models entirely from scratch. They generally fall into two camps: **Proprietary** (closed source, accessed via a website) and **Open Weights** (you can download the model for free).

| Creator        | Flagship Model Families | Approach | Specialty                                                                                                                            |
| -------------- | ----------------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| **OpenAI**     | GPT-4.5, o1, o3         | Closed   | Pioneers of the modern chatbot and the new reasoning (o-series) models.                                                              |
| **Google**     | Gemini 2.0, Gemma       | Hybrid   | Gemini handles massive context windows (reading whole books at once); Gemma is their free, open-weight sibling.                      |
| **Meta**       | Llama 3.3, Llama 4      | Open     | The undisputed king of open-source AI. Llama is the backbone for most independent researchers.                                       |
| **Anthropic**  | Claude 3.5, 3.7         | Closed   | Known for highly nuanced writing, great coding abilities, and safety.                                                                |
| **DeepSeek**   | DeepSeek-V3, R1         | Open     | A Chinese lab that shocked the world in 2025 by building highly efficient open reasoning models at a fraction of the cost of OpenAI. |
| **Mistral AI** | Mistral Large, Devstral | Hybrid   | A European startup famous for highly efficient MoE architectures and coding-focused agent models.                                    |
