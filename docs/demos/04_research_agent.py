"""
Demo 04 — Research Agent (multi-step, real-world tools)
========================================================
A more realistic agent that can:
  1. Fetch the raw text of any public URL
  2. Search Wikipedia for a topic summary
  3. Count tokens (rough estimate) in a block of text
  4. Extract key sentences (simple heuristic)

The agent chains these tools across multiple iterations to research a topic
and produce a structured summary — without any hard-coded pipeline.

Run:
    GROQ_API_KEY=<your-key> uv run python docs/demos/04_research_agent.py

Extra dependencies (standard library only — no pip installs needed):
  urllib.request, html.parser — both in stdlib
"""

import os
import re
import urllib.request
from html.parser import HTMLParser

from groq import Groq

from nanoagents import Agent

# ---------------------------------------------------------------------------
# LLM setup
# ---------------------------------------------------------------------------

client = Groq(api_key=os.environ["GROQ_API_KEY"])


def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=2048,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

agent = Agent(llm=call_llm, max_steps=10, max_retries=3)


# ---------------------------------------------------------------------------
# Tool helpers
# ---------------------------------------------------------------------------


class _TextExtractor(HTMLParser):
    """Minimal HTML → plain-text stripper using stdlib only."""

    def __init__(self):
        super().__init__()
        self._chunks: list[str] = []
        self._skip_tags = {"script", "style", "nav", "footer", "header"}
        self._current_skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self._skip_tags:
            self._current_skip += 1

    def handle_endtag(self, tag):
        if tag in self._skip_tags and self._current_skip:
            self._current_skip -= 1

    def handle_data(self, data):
        if not self._current_skip and data.strip():
            self._chunks.append(data.strip())

    def get_text(self) -> str:
        return " ".join(self._chunks)


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@agent.tool("fetch_url")
def fetch_url(url: str) -> str:
    """
    Fetch the plain-text content of a public URL (HTML is stripped).
    Returns the first 3000 characters to keep context manageable.
    Raises on HTTP errors or timeouts.
    """
    req = urllib.request.Request(url, headers={"User-Agent": "nanoagents-demo/0.1"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    parser = _TextExtractor()
    parser.feed(html)
    text = parser.get_text()
    return text[:3000] + ("…[truncated]" if len(text) > 3000 else "")


@agent.tool("wikipedia_summary")
def wikipedia_summary(topic: str) -> str:
    """
    Fetch the plain-English introduction section for a topic from Wikipedia.
    topic should be a short phrase, e.g. 'ReACT prompting' or 'large language model'.
    Returns up to 1500 characters of the summary.
    """
    encoded = urllib.request.quote(topic.replace(" ", "_"))
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
    req = urllib.request.Request(url, headers={"User-Agent": "nanoagents-demo/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            import json

            data = json.loads(resp.read())
        return data.get("extract", "No summary found.")[:1500]
    except Exception as exc:
        return f"Wikipedia lookup failed: {exc}"


@agent.tool("count_words")
def count_words(text: str) -> int:
    """Count the number of words in the provided text."""
    return len(text.split())


@agent.tool("extract_key_sentences")
def extract_key_sentences(text: str, n: int) -> str:
    """
    Extract the n most informative sentences from text using a simple
    heuristic (longer sentences that contain capital letters and numbers
    are ranked higher). Returns sentences joined by newlines.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text)

    def score(s: str) -> float:
        length_score = min(len(s.split()), 30) / 30
        has_numbers = 0.3 if re.search(r"\d", s) else 0
        has_caps = 0.2 if re.search(r"[A-Z]", s[1:]) else 0
        return length_score + has_numbers + has_caps

    ranked = sorted(sentences, key=score, reverse=True)
    return "\n".join(f"- {s.strip()}" for s in ranked[:n] if len(s.split()) > 5)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    task = (
        "Research the ReACT prompting technique for AI agents. "
        "Use the wikipedia_summary tool to get an overview, "
        "then extract the 5 most important sentences from it, "
        "and finally tell me how many words the summary contains."
    )

    print(f"\nTask: {task}\n{'=' * 60}")
    result = agent.run(task)
    print(f"\n{'=' * 60}\nFinal answer:\n{result}")
