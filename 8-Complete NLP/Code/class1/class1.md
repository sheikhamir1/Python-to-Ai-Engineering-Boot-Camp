# What is NLP

**Natural Language Processing (NLP)** is a branch of artificial intelligence (AI) that focuses on giving computers the ability to understand, interpret, and generate human language in a way that is both meaningful and useful.

Instead of requiring humans to speak in code or highly structured formats, NLP allows machines to process unstructured, natural language—whether it is typed text, spoken audio, or printed documents.

## The Two Halves of NLP

The field is generally divided into two core areas that work together:

| Branch                                   | What it does                                                                 | Real-World Example                                                                     |
| ---------------------------------------- | ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| **Natural Language Understanding (NLU)** | Analyzes text or speech to determine its meaning, intent, and sentiment.     | A customer service bot recognizing that a user is angry and asking for a refund.       |
| **Natural Language Generation (NLG)**    | Transforms data and machine-driven logic into conversational human language. | An AI summarizing a 20-page financial report into a three-paragraph executive summary. |

---

## How It Works: The Standard Pipeline

For a computer to "read" a sentence, it has to convert words into math. Here is the general process an NLP system uses to break down human language:

1. **Preprocessing:** The system cleans the raw data. This often involves converting all text to lowercase, removing punctuation, and stripping out "stop words" (common words like _and_, _the_, or _is_ that don't add much core meaning).
2. **Tokenization:** The cleaned text is chopped into smaller, digestible pieces called tokens. A token can be a whole word, a syllable, or even just a single character.
3. **Embedding:** This is where the translation to math happens. Each token is converted into a vector (a series of numbers) that represents its meaning. Words with similar meanings are given vectors that are mathematically close to each other.
4. **Modeling:** The numbers are fed into an AI model (like a neural network or a Transformer) that has been trained on massive amounts of text. The model analyzes the patterns and context to output a result, such as translating the text, flagging it as spam, or generating a reply.

## Where You Already Use NLP

You interact with NLP systems every day, often without realizing it:

- **Search Engines:** Autocompleting your queries and understanding the intent behind your typos.
- **Voice Assistants:** Siri, Alexa, and Google Assistant converting your spoken audio into text, understanding the command, and speaking a reply.
- **Email Clients:** Automatically categorizing emails into "Spam," "Promotions," or "Primary" inboxes.
- **Machine Translation:** Tools like Google Translate converting French text into English while maintaining the correct grammar and context.
