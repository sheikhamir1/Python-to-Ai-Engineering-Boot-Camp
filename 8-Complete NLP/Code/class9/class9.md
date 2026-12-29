# Tokenization in Natural Language Processing (NLP)

To understand how artificial intelligence reads text, we have to look at how it breaks that text down. Let's use the following short story as our example dataset:

> "The red car won the race. The blue car broke down. The crowd cheered loudly."

### Corpus

A corpus (plural: corpora) is the absolute highest level of your text data. It represents the entire collection of text you are feeding into the machine learning model. In the real world, a corpus could be the entire text of Wikipedia, a collection of 10,000 medical journals, or a single book.

**In our example:**
The entire three-sentence story, viewed as one single block of text, is our corpus.

### Documents (Sentence Tokenization)

A machine usually cannot process an entire giant corpus at once, so it breaks the corpus down into smaller, logical chunks called "documents." In many basic NLP tasks, a document is defined as a single sentence. The process of splitting a paragraph into these individual sentences is called **Sentence Tokenization**. This helps the AI understand where one complete thought ends and a new one begins.

**In our example:**
Our single corpus is tokenized into three separate documents:

1. "The red car won the race."
2. "The blue car broke down."
3. "The crowd cheered loudly."

### Words (Word Tokenization)

Once the text is broken into sentences, it must be broken down even further into "tokens." A token is the smallest unit of meaning, which is usually a single word. **Word Tokenization** is the process of chopping a sentence up by its spaces and punctuation marks so the computer can analyze the exact sequence of words.

**In our example:**
If we tokenize the first document ("The red car won the race."), the AI separates it into six individual word tokens:

- "The"
- "red"
- "car"
- "won"
- "the"
- "race"

_(Note: Depending on the specific tokenizer used, punctuation marks like periods are often separated and treated as their own tokens as well)._

### Vocabulary

The vocabulary is the master dictionary that the AI builds from your corpus. It is a list of all the **unique** words that appear in the text. Building a vocabulary is crucial because it tells the AI exactly how many distinct words it needs to learn and recognize. When building a vocabulary, NLP systems usually convert all text to lowercase so that words capitalized at the beginning of a sentence aren't counted as entirely new words.

**In our example:**
If we extract every word from our three sentences, make them lowercase, and remove all the duplicates (like the word "car", which appears twice), our vocabulary consists of these 11 unique words:

- the, red, car, won, race, blue, broke, down, crowd, cheered, loudly.
