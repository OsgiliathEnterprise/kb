---
title: A Stateful LLM Chatbot Is Just a While Loop and a Message List
diataxis: Tutorial
domain: ai-machine-learning
topic: agent-architecture
source: DZone AI/ML
source_url: https://dzone.com/articles/build-python-chatbot
date: 2026-12-10
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- tutorials
---
# A Stateful LLM Chatbot Is Just a While Loop and a Message List

Hemant Gupta, DZone (Dec 9 2026). The single concept that turns "chatbot magic" into engineering: **LLMs have no memory between API calls.** Every request is a blank slate — the model reads what you send, writes a reply, keeps nothing. A chatbot "remembers" only because the program wrapping the model resends the entire conversation every time:

```
You -> your program -> model -> reply -> you -> (repeat)
```

Your program sits in the middle and **owns the history**. That list is the chatbot's memory. (Related vault note: agent loops add tool/observation messages on top of this same list — every agent framework still has this at its core.)

## Setup

Python 3.9+, one API key. The shape carries over to any chat-style API:

```shell
mkdir ai-chatbot && cd ai-chatbot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install openai python-dotenv
```

`.env` next to the scripts (keep the model name here, not hard-coded — model names get retired often):

```shell
OPENAI_API_KEY=sk-you…here
OPENAI_MODEL=gpt-4o-mini
```

**Add `.env` and `.venv/` to `.gitignore` before writing any code** — leaked keys in public repos are picked up by scanners within minutes.

## Step 1: One question, one answer (`ask_once.py`)

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                      # pulls values from .env into the environment
client = OpenAI()                  # picks up OPENAI_API_KEY automatically
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Explain Artificial Intelligence in simple words."}],
)

print(response.choices[0].message.content)
```

Two details everything else builds on:

1. **`messages` is a list of `{role, content}` dicts, not a string** — even a single question is a one-element list. That shape is what makes conversations possible.
2. **The answer is nested** at `response.choices[0].message.content` — `choices` exists because the API can return several alternatives; index 0 by default.

Experiment that proves statelessness: ask `"What did I just ask you?"` and rerun. The model has no idea — as far as it is concerned, this is the first and only message it has ever seen.

## Step 2: The loop that keeps the conversation (`chatbot.py`)

```python
import os
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# This list IS the chatbot's memory.
messages = [
    {
        "role": "system",
        "content": "You are a friendly, helpful AI assistant. Keep answers clear and concise.",
    }
]

print("AI Chatbot ready! Type 'exit' to quit.\n")

while True:
    user_input = input("You: ").strip()
    if not user_input:
        continue
    if user_input.lower() in {"exit", "quit", "bye"}:
        print("AI: Goodbye!")
        break

    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(model=MODEL, messages=messages)
        reply = response.choices[0].message.content
    except OpenAIError as err:
        print(f"[Error] {err}\n")
        messages.pop()  # roll back the user turn that never got an answer
        continue

    messages.append({"role": "assistant", "content": reply})
    print(f"AI: {reply}\n")
```

Loop invariants worth internalizing:

- **System message goes first, once.** The user never sees it; the model reads it on every call because it stays at the top of the list.
- **Empty input and exit words are handled before any API call** — otherwise a stray Enter costs a request.
- **The error branch rolls back with `pop()`.** Without it, a failed request leaves a question with no answer, and the next successful call sees two consecutive user messages. Catch `OpenAIError`, not bare `Exception`, so genuine bugs still crash loudly.
- **The assistant reply is appended after the call** — the line people forget, and the one that makes follow-up questions work.

### The assistant-append experiment

Comment out `messages.append({"role": "assistant", ...})` and test:

- *"My favorite color is blue" → "What's my favorite color?"* still works — **your** messages are still in the list.
- *"Give me three tips..." → "Expand on the second tip"* fails ("Which tip?"). The model has no record of its own answer.

The conversation becomes one-sided: it remembers you, but not itself. Proof that the history is just a list your code maintains — **both sides** must be in it.

## The three roles

| Role | What it's for | Who writes it |
| --- | --- | --- |
| `system` | Behavior, persona, ground rules | You, the developer |
| `user` | The question or request | The person chatting |
| `assistant` | The model's earlier replies | The model, stored and resent by your code |

Practical notes:

- You can **write `assistant` messages yourself** — seeding a sample Q + hand-written ideal answer is cheap few-shot prompting, and it's how you reload a saved chat from a database.
- Newer OpenAI models also accept a `developer` role doing what `system` does; `system` still works with Chat Completions.
- Tool calling introduces a fourth role, `tool`, carrying the result of a function your code ran on the model's behalf.
- **The system prompt is not a security boundary.** If a rule really matters ("never reveal account data"), enforce it in your code, not just in the prompt.

## The hidden cost of remembering everything

```
Turn 1: [system, user1]
Turn 2: [system, user1, assistant1, user2]
Turn 3: [system, user1, assistant1, user2, assistant2, user3]
```

Every turn **resends everything**, so you pay input tokens on every call — long chats get slower and more expensive per message, then hit the context limit. Simplest fix, a sliding window:

```python
MAX_HISTORY = 20  # roughly the last 10 exchanges

def recent(history):
    return [history[0]] + history[1:][-MAX_HISTORY:]

# inside the loop:
response = client.chat.completions.create(model=MODEL, messages=recent(messages))
```

The full list stays in memory (for saving later); only the recent slice goes to the API. Trade-off: the bot forgets older details. Summarizing old turns or storing facts separately scales further, but a window is enough for most small projects.

## Mistakes checklist

- **Committing `.env`** — the one with real financial consequences.
- **A model name your account can't use** — 404 / `model_not_found`; check `.env` before debugging anything else.
- **Forgetting the assistant append** — each message answers fine in isolation, follow-ups fall apart.
- **Rules in a user message** — works, but they mix with user input and carry less weight than a proper system message.

## Where this goes next

What you built is an *assistant* (waits, then responds). An *agent* is the same loop with abilities added: the model asks your code to run a function (search, calculator, DB query), your code runs it, appends the result to the message list, and the loop continues. None of that replaces this core — every agent framework examined still reduces to a list of messages, a call to the model, and code deciding what to append next. Debugging exotic agent failures usually means debugging this list.

Exercises: (1) give the system prompt a persona with a hard format rule; (2) `stream=True` and print tokens as they arrive; (3) add the sliding window and print `len(messages)` each turn; (4) save `messages` to JSON on exit and load on startup — memory across sessions.

## References

- **Original article — Hemant Gupta, DZone (Dec 9 2026)**: https://dzone.com/articles/build-python-chatbot
- **OpenAI Chat Completions API reference (message roles, choices)**: https://platform.openai.com/docs/api-reference/chat
- **OpenAI guide: prompt engineering / system prompts**: https://platform.openai.com/docs/guides/prompt-engineering
