# Architecture

This document explains how `nanoagents` works internally.  
Read this before contributing to the core loop or adding new abstractions.

---

## Mental Model

`nanoagents` is a thin shell around the **ReACT** pattern:

```
Task
 │
 ▼
┌──────────────────────────────────────┐
│  for step in range(max_steps):       │
│                                      │
│   prompt = format(task, tools, hist) │
│   raw    = llm(prompt)               │
│   parsed = parse(raw)                │
│                                      │
│   if parsed.final_answer → return    │
│   if parsed.action:                  │
│     obs = tool.execute(action_input) │
│     history.append(step)             │
└──────────────────────────────────────┘
```

Every concept in the codebase maps directly onto one of those lines.

---

## Class Responsibilities

### `Tool`

Wraps a Python callable with the metadata the LLM needs to choose and invoke it.

```
Tool
├── name     → identifier the LLM uses in JSON output
├── desc     → natural-language description injected into the prompt
├── schema   → [{name, type}, …] auto-parsed from function signature
└── execute(**kwargs) → calls the underlying callable
```

Schema parsing uses `inspect.signature` — type annotations drive the `type` field.  
Missing annotations default to `"str"`.

---

### `ToolRegistry`

A `dict[str, Tool]` with a decorator factory.

```
ToolRegistry
├── register(tool)             → tools[tool.name] = tool
├── get(name) → Tool | None   → dict lookup
├── list() → str              → newline-joined __str__ of all tools (injected into prompt)
└── decorator(name, desc)     → returns @agent.tool(name) decorator
```

---

### `Step`

Immutable record of one ReACT iteration for use in the history prompt.

```
Step
├── index          → iteration number (1-based)
├── thought        → LLM's internal reasoning
├── action         → tool name chosen
├── input          → tool arguments dict
└── obs            → tool output string
```

`__str__` formats the step for inclusion in the next prompt.

---

### `ResponseParser`

Single static method. Extracts the first ` ```json … ``` ` block from LLM output and `json.loads` it.  
Falls back to `{"thought": raw_text, "action": "", "action_input": ""}` on failure.

Expected JSON shape:

```json
{
  "thought": "…",
  "action": "tool_name",
  "action_input": {"arg1": "value"},
  "final_answer": "…"
}
```

- `final_answer` presence signals the loop to terminate.
- `action` and `action_input` are mutually required when `final_answer` is absent.

---

### `PromptFormatter`

Single static method. Produces the full prompt string:

```
[Task description]
[Tool catalogue — ToolRegistry.list()]
[JSON response schema]
[Step history — joined Step.__str__]
```

The prompt is designed to be model-agnostic: any instruction-following LLM with JSON output support should work.

---

### `Agent`

Orchestrator. Owns the registry, parser, and the main loop.

```
Agent
├── llm          → Callable[[str], str]
├── max_steps    → loop bound
├── max_retries  → retry bound for LLM and tool calls
├── registry     → ToolRegistry
├── parser       → ResponseParser
│
├── tool(name)                → registry.decorator shortcut
├── add_tool(name, func, desc)→ registry.register shortcut
├── _execute_with_retry(tool, inputs) → retries tool.execute up to max_retries
├── _retry_llm(prompt, prev)  → re-prompts with correction context on bad JSON
└── run(task) → str           → main ReACT loop
```

---

## Data Flow

```
agent.run("task")
    │
    ├─ PromptFormatter.format(task, registry, history=[])
    │       └─ returns prompt string
    │
    ├─ llm(prompt)
    │       └─ returns raw string (may contain <think> tags)
    │
    ├─ re.sub(<think>…</think>)   ← strip reasoning traces
    │
    ├─ ResponseParser.parse(raw)
    │       └─ returns dict
    │
    ├─ [validation] if thought + (action or final_answer) missing:
    │       └─ _retry_llm(prompt, raw) → re-prompt up to max_retries
    │
    ├─ Step(thought, i+1)
    │
    ├─ if final_answer → return final_answer
    │
    ├─ tool = registry.get(action)
    ├─ obs  = _execute_with_retry(tool, inputs)
    │
    ├─ step.set_action(action, inputs)
    ├─ step.set_obs(obs)
    ├─ history.append(step)
    │
    └─ next iteration
```

---

## Extension Points

### Custom LLM

`llm` is `Callable[[str], str]`. Any function that takes a prompt string and returns text works:

```python
# OpenAI
def call_openai(prompt: str) -> str:
    ...

# Local Ollama
def call_ollama(prompt: str) -> str:
    ...
```

### Custom Prompt Format

Subclass or monkey-patch `PromptFormatter.format` if you need a different prompt structure (e.g., chat-format, few-shot examples).

### Async Support (not yet implemented)

`run` is synchronous. If you need async tool execution, the natural extension is:
1. An `AsyncToolRegistry` where tools are `async def`.
2. An `async def run(task)` that `await`s tool dispatch.

This would be a non-breaking addition alongside the sync API — a good first contribution.

---

## File Map

```
nanoagents/nanoagent.py
│
├── _parse_schema(func)       → module-level helper
├── class Tool
├── class ToolRegistry
├── class Step
├── class ResponseParser
├── class PromptFormatter
└── class Agent
```

All six abstractions live in one file intentionally — `nanoagents` is nano.  
If the file grows beyond ~300 lines, extract into a `nanoagents/` sub-package with `core.py`, `tool.py`, etc., and re-export from `__init__.py`.
