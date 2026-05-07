# Changelog

All notable changes to **nanoagents** are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).  
Version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Changed
- Migrated build tooling from **Poetry** to **uv** (`pyproject.toml` now follows PEP 621 + PEP 735).
- Build backend switched from `poetry-core` to `hatchling`.
- Dev dependencies (`pytest`, `ruff`) moved to `[dependency-groups] dev`.
- `ruff` and `pytest` configuration consolidated into `pyproject.toml` (`[tool.ruff]`, `[tool.pytest.ini_options]`).
- Project URLs added to `[project.urls]`.
- `CONTRIBUTING.md` updated: all commands now use `uv run`; env setup uses `uv sync`.

---

## [0.1.0] — 2026-05-07

### Added
- `Agent` class implementing the ReACT (Reason + Act) loop.
- `Tool` and `ToolRegistry` for registering and dispatching callable tools.
- `@agent.tool(name)` decorator and `agent.add_tool(name, func, desc)` imperative API.
- `ResponseParser` — extracts structured JSON from LLM markdown code blocks.
- `PromptFormatter` — builds the system prompt with tool catalogue and step history.
- `Step` — tracks thought, action, action_input, and observation per iteration.
- Configurable `max_steps` and `max_retries` on `Agent`.
- Auto-retry loop for malformed LLM responses.
- `<think>...</think>` tag stripping for reasoning model compatibility.
- Initial `tests/test.py` integration smoke test (requires `GROQ_API_KEY`).
- `pyproject.toml` with Poetry build system targeting Python ≥ 3.11.
- Apache 2.0 license.
- `README.md` with installation, quick-start, and API reference.
- `CONTRIBUTING.md` with branching, style, testing, and PR process.
- `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1).
- `docs/architecture.md` — internals walkthrough.

[Unreleased]: https://github.com/codebasics-community/nanoagents/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/codebasics-community/nanoagents/releases/tag/v0.1.0
