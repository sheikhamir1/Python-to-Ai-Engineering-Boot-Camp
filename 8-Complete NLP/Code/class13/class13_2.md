# What is Recurrent Neural Networks (RNNs) from scratch

## 1. The Connection to the Previous Topic

In our previous discussion on **Average Word2Vec**, we hit a massive roadblock. While we finally had dense, meaningful numbers for individual words (Embeddings), the only way we knew how to process a whole sentence was to average those numbers together.

By averaging the words or throwing them into a "bag," we completely destroyed the **order of the words**. The system could not tell the difference between _"The dog bit the man"_ and _"The man bit the dog."_

To build a true AI, engineers needed a neural network that understood **time and sequence**. The AI needed to read a sentence exactly like a human does: from left to right, word by word, remembering what happened a few seconds ago.

This specific need gave birth to the **Recurrent Neural Network (RNN)**.

---

## 2. What is a Recurrent Neural Network (RNN)?

A traditional Artificial Neural Network (often called a Feedforward Network) has severe amnesia. If you feed it word #1, it processes it and forgets it instantly. When you feed it word #2, it has no memory of word #1.

An **RNN** is a special type of neural network equipped with an internal "loop".
Instead of just passing data forward and throwing it away, an RNN has a **Hidden State** (a memory bank). When it processes a word, it takes notes, updates its memory, and passes that memory _back into itself_ to be used when looking at the very next word.

---

## 3. How an RNN Works (The Mechanics)

Let’s look at a simple NLP example. We want to train an RNN to predict the next word in this sentence: **"The dog barks."**

An RNN processes this sequence one "timestep" at a time, reusing the exact same neural network (the same mathematical weights) at every step.

- **Timestep 1 (Input = "The"):**
  The RNN receives the Word Embedding for "The". Because this is the first word, its internal memory is currently blank (a vector of zeros). It processes the word "The," makes a guess about what comes next, and **updates its memory** to essentially say: _"I just saw an article."_
- **Timestep 2 (Input = "dog"):**
  The RNN receives the embedding for "dog." **Crucially, it also receives the updated memory from Timestep 1**. It combines the new word ("dog") with the memory ("I just saw an article"). It makes a prediction, and updates its memory again: _"I just saw a subject, 'the dog'."_
- **Timestep 3 (Input = "barks"):**
  The RNN receives the embedding for "barks" and combines it with the memory of "The dog."

Because of this looping architecture, by the time the RNN reaches the end of a sentence, its final Hidden State contains a mathematical summary of the _entire sequence in the correct order_.

---

## 4. The Fatal Limitations of the RNN

If RNNs solved the word-order problem, why don't we use them to build ChatGPT today? Because standard RNNs suffer from two catastrophic flaws.

### A. The Vanishing Gradient Problem (Short-Term Memory Loss)

This is the most famous flaw in deep learning. To learn, neural networks use calculus (gradients) to adjust their weights when they make a mistake.
Because an RNN reuses the exact same mathematical matrix at every single timestep, it ends up multiplying the same numbers together repeatedly.

If that number is slightly less than 1 (like 0.9), multiplying it by itself 50 times causes the number to shrink to almost zero (it "vanishes").

- **What this means in plain English:** The RNN has terrible short-term memory. If you give it a long paragraph that starts with _"I grew up in France..."_ and ends 100 words later with \_"I speak fluent [ ___ ],"\_ the RNN will completely forget the word "France" because the mathematical signal faded away. It cannot connect long-term dependencies.

### B. Brutally Slow Training (No Parallelization)

Modern AI relies on processing massive amounts of data instantly. Standard neural networks process all data simultaneously (in parallel).
An RNN **cannot** do this. Because Timestep 3 relies on the memory from Timestep 2, the RNN must process the sentence strictly one word at a time. You cannot speed it up. Processing a 1,000-page book word-by-word is computationally agonizing.

---

## 5. What is Directly Connected to the RNN? (The Next Evolutions)

Because the basic RNN failed at reading long texts, it directly triggered the invention of the next major milestones in NLP history:

1. **LSTMs (Long Short-Term Memory Networks):**
   Invented to fix the Vanishing Gradient problem. LSTMs are advanced RNNs that contain internal "gates" (like a Forget Gate and an Input Gate). These gates allow the network to manually decide, _"This word is useless, forget it"_ or _"This word is highly important, keep it in memory for the next 100 words."_
2. **GRUs (Gated Recurrent Units):**
   A streamlined, faster version of the LSTM that does a similar job of preserving long-term memory using slightly less computing power.
3. **Seq2Seq (Sequence-to-Sequence):**
   Engineers realized they could glue two RNNs together. The first RNN (the Encoder) reads an English sentence and compresses it into a memory vector. The second RNN (the Decoder) takes that memory and unpacks it into French. This was the birth of modern Machine Translation.
4. **Transformers (The End of the RNN):**
   Eventually, researchers got tired of how slow the word-by-word looping of the RNN was. In 2017, they invented the **Transformer architecture** (which powers LLMs today). Transformers completely threw away the RNN "loop" and instead used an "Attention Mechanism" to read every word in a sentence simultaneously, finally fixing both the speed problem and the memory problem.
