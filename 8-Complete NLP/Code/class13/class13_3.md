# Understanding **RNN Forward Propagation Through Time**

## 1. The Connection: Unrolling the Loop

In our previous discussion, you learned that an RNN has an internal "loop" that passes memory back into itself.

When you hear the phrase **"Forward Propagation Through Time,"** it is simply the formal, mathematical name for how that loop actually operates when you feed a sentence into it.

To understand the math, engineers use a visual trick called **"Unrolling the Network."**
Instead of looking at a single neural network spinning in a circle, imagine cloning that exact same network and lining up the clones from left to right.

- Clone 1 looks at Word 1 (Timestep 1).
- Clone 2 looks at Word 2 (Timestep 2).
- Clone 3 looks at Word 3 (Timestep 3).

Forward propagation is the act of pushing data from left to right through these clones, carrying the memory forward step-by-step.

---

## 2. The Three "Rules" (Weight Matrices)

Before we push data through the network, you must understand that an RNN uses three specific sets of mathematical rules, called **Weight Matrices**. Because the RNN reuses the _exact same_ network at every timestep, these three rules never change during forward propagation:

1. **$W_x$ (The Input Rule):** Decides how much attention to pay to the brand new word coming in.
2. **$W_h$ (The Memory Rule):** Decides how much attention to pay to the past memory.
3. **$W_y$ (The Output Rule):** Decides how to turn the current thought into a final guess (like predicting the next word).

---

## 3. Step-by-Step: The Forward Propagation Mechanics

Let’s process a simple sequence. We want the RNN to read the words **"I", "love", "AI"** one by one.

### Timestep 1 ($t=1$): Input = "I"

At the very beginning, the network has no past memory. The initial hidden state (memory) is just a vector of zeros: $h_0 = 0$.

1. **Read the Input:** The network takes the Word Embedding for "I", denoted as $x_1$.
2. **Calculate the New Memory ($h_1$):** It multiplies the input by the Input Rule ($W_x$). Because there is no past memory, it ignores the Memory Rule. It runs this through an activation function (usually $tanh$, which squashes the numbers between -1 and 1 to keep them stable).

$$h_1 = \tanh(W_x \cdot x_1 + 0)$$

3. **Make a Prediction ($y_1$):** It takes this new memory, applies the Output Rule ($W_y$), and predicts what word should come next.

$$y_1 = \text{softmax}(W_y \cdot h_1)$$

### Timestep 2 ($t=2$): Input = "love"

This is where the "Through Time" magic happens. The network now has a past memory ($h_1$) from reading the word "I".

1. **Read the Input:** The network takes the embedding for "love" ($x_2$).
2. **Calculate the New Memory ($h_2$):** Now, the RNN must blend the present with the past. It multiplies the new word by the Input Rule ($W_x \cdot x_2$), and it multiplies the past memory by the Memory Rule ($W_h \cdot h_1$). It adds them together.

$$h_2 = \tanh(W_h \cdot h_1 + W_x \cdot x_2)$$

_(Translation: The new memory is a blend of "I" and "love")._ 3. **Make a Prediction ($y_2$):** It uses this blended memory to predict the next word.

$$y_2 = \text{softmax}(W_y \cdot h_2)$$

### Timestep 3 ($t=3$): Input = "AI"

The network repeats the exact same process.

1. **Read the Input:** It takes the embedding for "AI" ($x_3$).
2. **Calculate the Final Memory ($h_3$):** It blends the new word with the memory of the entire sentence so far ($h_2$).

$$h_3 = \tanh(W_h \cdot h_2 + W_x \cdot x_3)$$

3. **Make a Prediction ($y_3$):** The final output is generated.

---

## 4. Why is this so important for a GenAI Engineer?

Understanding this specific mathematical flow explains exactly _why_ RNNs fail (which we discussed in the previous topic).

Look closely at the formula for Timestep 3:

$$h_3 = \tanh(W_h \cdot h_2 + W_x \cdot x_3)$$

Notice that $h_2$ is already a product of multiplying by $W_h$. And $h_1$ was also a product of multiplying by $W_h$.
Because you are "unrolling" the network through time, you are forcing the computer to multiply the **exact same weight matrix ($W_h$)** by itself over and over again at every single step.

If you multiply a fraction (like 0.5) by itself 100 times for a 100-word sentence, the number becomes so microscopically small that the computer rounds it to zero. The memory from step 1 mathematically disappears by step 100. This is the **Vanishing Gradient Problem** in action.

Understanding Forward Propagation Through Time proves mathematically why the industry was forced to abandon basic RNNs and invent LSTMs (which added complex gates to protect the memory from vanishing) and eventually Transformers.
