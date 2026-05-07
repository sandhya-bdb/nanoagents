# Demos

Each file is a standalone script. Install the demos dependency group, set your `GROQ_API_KEY`, and run:

```bash
# Install demo dependencies (adds groq to the venv)
uv sync --group demos

# Run a demo
GROQ_API_KEY=<your-key> uv run python docs/demos/<filename>.py
```

| File | What it shows |
|---|---|
| `01_calculator.py` | Basic setup — arithmetic tools, the decorator API |
| `02_string_tools.py` | String manipulation agent — more tools, `add_tool` API |
| `03_llm_providers.py` | Wiring different LLM providers (Groq, OpenAI, Anthropic, Ollama) |
| `04_research_agent.py` | Multi-tool agent with web fetch + summarise — realistic use-case |

> **Note**: demos call real LLMs. All examples default to Groq's `llama-3.3-70b-versatile`.  
> `03_llm_providers.py` shows adapters for other providers — install only what you need (`pip install openai`, `pip install anthropic`, etc.).

