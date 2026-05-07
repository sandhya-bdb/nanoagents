"""
Demo 03 — LLM Provider Adapters
================================
nanoagents is LLM-agnostic. The only contract is:

    call_llm(prompt: str) -> str

This file shows how to build that callable for the most common providers.
Uncomment the one you want and pass it to Agent().

Run:
    GROQ_API_KEY=<your-key> uv run python docs/demos/03_llm_providers.py
"""

import os

from nanoagents import Agent

# ---------------------------------------------------------------------------
# Option A — Groq  (pip install groq)
# ---------------------------------------------------------------------------


def make_groq_llm(model: str = "llama-3.3-70b-versatile"):
    from groq import Groq

    client = Groq(api_key=os.environ["GROQ_API_KEY"])

    def call_llm(prompt: str) -> str:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        return response.choices[0].message.content

    return call_llm


# ---------------------------------------------------------------------------
# Option B — OpenAI  (pip install openai)
# ---------------------------------------------------------------------------


def make_openai_llm(model: str = "gpt-4o-mini"):
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def call_llm(prompt: str) -> str:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        return response.choices[0].message.content

    return call_llm


# ---------------------------------------------------------------------------
# Option C — Anthropic  (pip install anthropic)
# ---------------------------------------------------------------------------


def make_anthropic_llm(model: str = "claude-3-haiku-20240307"):
    import anthropic

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    def call_llm(prompt: str) -> str:
        message = client.messages.create(
            model=model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    return call_llm


# ---------------------------------------------------------------------------
# Option D — Ollama (local, no API key needed)  (pip install ollama)
# ---------------------------------------------------------------------------


def make_ollama_llm(model: str = "llama3"):
    import ollama

    def call_llm(prompt: str) -> str:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        return response["message"]["content"]

    return call_llm


# ---------------------------------------------------------------------------
# Option E — Any OpenAI-compatible endpoint (e.g. Together AI, Fireworks, vLLM)
# ---------------------------------------------------------------------------


def make_openai_compat_llm(base_url: str, api_key: str, model: str):
    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)

    def call_llm(prompt: str) -> str:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
        )
        return response.choices[0].message.content

    return call_llm


# ---------------------------------------------------------------------------
# Demo — pick a provider, run a task
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Change this line to try a different provider:
    call_llm = make_groq_llm()
    # call_llm = make_openai_llm()
    # call_llm = make_anthropic_llm()
    # call_llm = make_ollama_llm()

    agent = Agent(llm=call_llm)

    @agent.tool("add")
    def add(a: int, b: int) -> int:
        """Add two integers."""
        return a + b

    @agent.tool("multiply")
    def multiply(a: int, b: int) -> int:
        """Multiply two integers."""
        return a * b

    result = agent.run("What is (7 + 8) * 12?")
    print(f"\nAnswer: {result}")
