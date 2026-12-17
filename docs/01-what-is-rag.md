# 1. What is RAG

RAG stands for Retrieval-Augmented Generation. A RAG system looks up relevant text first, then asks a language model to answer using that text.

## The problem

A language model knows what it saw during training. It has never read your meeting notes, your company wiki, or the PDF you downloaded this morning. If you ask about them, it either says it does not know or invents an answer that sounds right.

You have three ways to fix this.

| Approach | How it works | Trade-off |
|---|---|---|
| Paste everything into the prompt | Include the whole document with every question | Works for one short file. Fails when your files exceed the model's context window, and costs more tokens on every call. |
| Fine-tune the model | Train it further on your documents | Slow, expensive, and hard to update. The model still invents details. |
| RAG | Search your documents, paste only the best matches | Cheap, easy to update, and you can see which passages the model used. |

RAG wins for most "chat with my documents" projects because you change the answer by changing the files. No training happens.

## The idea

Think of an open-book exam. A student who has not memorized the textbook can still answer well if they find the right page first. RAG gives the model that page.

The system works in two phases.

**Phase 1: ingest (runs once, or when your files change)**

1. Read your documents.
2. Cut each one into chunks of a few sentences.
3. Turn each chunk into a vector, which is a list of numbers that captures its meaning.
4. Save the chunks and vectors.

**Phase 2: ask (runs on every question)**

1. Turn the question into a vector the same way.
2. Compare it to every saved vector and pick the closest few chunks.
3. Write a prompt that contains those chunks and the question.
4. Send the prompt to the language model and print its answer.

The three words in the name map to these steps. Retrieval is step 2. Augmented is step 3, where the prompt gains extra context. Generation is step 4.

## Why it works

Search by meaning beats search by keyword. A question like "how long does a shot take?" shares no words with the sentence "a standard shot takes 25 to 30 seconds" beyond "shot" and "takes", yet an embedding model places the two close together. Chapter 2 explains how.

## What RAG does not fix

- **Missing information.** If no chunk contains the answer, the model has nothing to work with. Your prompt must tell it to say "I don't know" in that case. This project's prompt does.
- **Bad retrieval.** If the search returns the wrong chunks, the model answers from the wrong text. Most RAG problems start here, which is why `ask` prints the retrieved chunks before the answer.
- **Model mistakes.** A model can still misread a correct chunk. Small local models do this more often than large hosted ones.

## Where to go next

Read [Key concepts](02-key-concepts.md) for the vocabulary, then [Project tour](03-project-tour.md) to see each step in code.
