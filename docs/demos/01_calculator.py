"""
Demo 01 — Calculator Agent
==========================
The most basic nanoagents setup.

Covers:
- Wiring your own LLM callable
- Registering tools with the @agent.tool() decorator
- Running a multi-step arithmetic task

Run:
    GROQ_API_KEY=<your-key> uv run python docs/demos/01_calculator.py
"""

import os

from groq import Groq

from nanoagents import Agent

# ---------------------------------------------------------------------------
# 1. Define your LLM callable
#    Any function (sync) that accepts a prompt string and returns a string.
# ---------------------------------------------------------------------------

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# 2. Create the agent
# ---------------------------------------------------------------------------

agent = Agent(llm=call_llm, max_steps=8)


# ---------------------------------------------------------------------------
# 3. Register tools with the @agent.tool() decorator
#    - The decorator name is what the LLM uses to call the tool.
#    - The docstring becomes the tool's description in the prompt.
# ---------------------------------------------------------------------------


@agent.tool("add")
def add(a: int, b: int) -> int:
    """Add two integers and return the result."""
    return a + b


@agent.tool("subtract")
def subtract(a: int, b: int) -> int:
    """Subtract b from a and return the result."""
    return a - b


@agent.tool("multiply")
def multiply(a: int, b: int) -> int:
    """Multiply two integers and return the result."""
    return a * b


@agent.tool("divide")
def divide(a: float, b: float) -> float:
    """Divide a by b. Raises ValueError if b is zero."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


# ---------------------------------------------------------------------------
# 4. Run a task that requires multiple steps
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    task = "What is ((144 + 56) * 3 - 200) / 4?"
    print(f"\nTask: {task}\n")
    result = agent.run(task)
    print(f"\nFinal answer: {result}")
