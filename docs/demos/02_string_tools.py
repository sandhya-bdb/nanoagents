"""
Demo 02 — String Tools Agent
=============================
Shows the imperative `agent.add_tool()` API alongside the decorator API,
and demonstrates tools that return structured text rather than numbers.

Covers:
- Mixing @agent.tool() and agent.add_tool() in the same agent
- Tools that operate on strings
- Passing a custom description to add_tool()

Run:
    GROQ_API_KEY=<your-key> uv run python docs/demos/02_string_tools.py
"""

import os

from groq import Groq

from nanoagents import Agent

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )
    return response.choices[0].message.content


agent = Agent(llm=call_llm, max_steps=6)

# ---------------------------------------------------------------------------
# Decorator-style registration
# ---------------------------------------------------------------------------


@agent.tool("word_count")
def word_count(text: str) -> int:
    """Count the number of words in the given text."""
    return len(text.split())


@agent.tool("char_count")
def char_count(text: str) -> int:
    """Count the number of characters (excluding spaces) in the given text."""
    return len(text.replace(" ", ""))


@agent.tool("to_uppercase")
def to_uppercase(text: str) -> str:
    """Convert all characters in text to uppercase."""
    return text.upper()


@agent.tool("reverse_words")
def reverse_words(text: str) -> str:
    """Reverse the order of words in the given text."""
    return " ".join(text.split()[::-1])


# ---------------------------------------------------------------------------
# Imperative registration — useful for lambdas or runtime-built tools
# ---------------------------------------------------------------------------

agent.add_tool(
    name="extract_initials",
    func=lambda text: "".join(w[0].upper() for w in text.split()),
    desc="Extract the first letter of each word from the given text and join them as uppercase initials.",
)

# ---------------------------------------------------------------------------
# Run tasks
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    tasks = [
        "How many words are in 'The quick brown fox jumps over the lazy dog'?",
        "What are the initials of 'artificial general intelligence'?",
        "Reverse the words in 'nanoagents makes agents simple'.",
    ]

    for task in tasks:
        print(f"\nTask : {task}")
        result = agent.run(task)
        print(f"Answer: {result}")
        print("-" * 60)
