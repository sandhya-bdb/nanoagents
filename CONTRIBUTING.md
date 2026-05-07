# Contributing to nanoagents

Thanks for your interest in improving **nanoagents**.  
This document covers everything you need to submit a high-quality contribution.

---

## Table of Contents

- [Ground Rules](#ground-rules)
- [Getting Started](#getting-started)
- [Branching Strategy](#branching-strategy)
- [Code Style](#code-style)
- [Testing](#testing)
- [Commit Conventions](#commit-conventions)
- [Pull Request Process](#pull-request-process)
- [What We Accept](#what-we-accept)
- [What We Don't Accept](#what-we-dont-accept)

---

## Ground Rules

- Be direct and respectful. Read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Keep changes **focused**. One logical change per PR.
- **No new mandatory dependencies.** The library must install with zero transitive deps.
- All public behaviour must be covered by tests before a PR can merge.
- **Never push directly to `main` or `dev`.** Branch protection is enforced server-side — pushes will be rejected.
  PRs are the only path to either branch.

---

## Getting Started

### 1. Fork and clone

```bash
# Fork https://github.com/codebasics-community/nanoagents first, then:
git clone https://github.com/<your-username>/nanoagents.git
cd nanoagents
```

### 2. Set up the environment

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) if you haven't already:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then sync the project (creates `.venv` and installs all deps including the `dev` group):

```bash
uv sync
```

You don't need to activate the venv — prefix any command with `uv run` and it will use the project environment automatically.

### 3. Verify the setup

```bash
uv run pytest tests/
uv run ruff check nanoagents/
```

Both commands should exit cleanly before you start making changes.

---

## Branching Strategy

| Branch      | Purpose                                         |
|-------------|-------------------------------------------------|
| `main`      | Stable, tagged releases only. Never commit directly. |
| `dev`       | Integration branch. PRs target here first.      |
| `feat/<name>` | New features (`feat/streaming-support`).      |
| `fix/<name>`  | Bug fixes (`fix/json-parse-edge-case`).       |
| `docs/<name>` | Documentation only (`docs/architecture`).    |
| `chore/<name>`| Tooling, CI, dependencies (`chore/add-ruff`). |

**Always branch off `dev`, not `main`.**

```bash
git checkout dev
git pull origin dev
git checkout -b feat/your-feature-name
```

---

## Code Style

We use **[Ruff](https://docs.astral.sh/ruff/)** for linting and formatting.

```bash
# Check
uv run ruff check nanoagents/

# Auto-fix safe issues
uv run ruff check --fix nanoagents/

# Format
uv run ruff format nanoagents/
```

### Style conventions

- **Small, named functions** — if a function needs a comment to explain what it does, split it.
- **Explicit type annotations** at all public boundaries (`Agent`, `Tool`, public methods).
- **`async/await` over callbacks** for any async work added in future.
- No `print` statements in library code — use `logging` or let callers handle output.
- Keep `nanoagent.py` under 300 lines. Extract into new modules when it grows.

---

## Testing

Tests live in `tests/`. Run them with:

```bash
uv run pytest tests/ -v
```

### Test categories

| Category    | Convention                                | When required     |
|-------------|-------------------------------------------|-------------------|
| Unit        | `tests/unit/test_*.py`                   | Every change      |
| Integration | `tests/integration/test_*.py`            | New features      |
| Smoke       | `tests/test.py` (existing LLM smoke test) | Manually, with key |

### Writing tests

- **Unit tests must not call a real LLM.** Use a stub or `MagicMock`.
- Name tests descriptively: `test_tool_not_found_returns_error_message`.
- Keep each test focused on a single behaviour.

**Example stub LLM for unit tests:**

```python
def make_stub_llm(responses: list[str]):
    """Returns a callable that cycles through provided responses."""
    it = iter(responses)
    def llm(prompt: str) -> str:
        return next(it)
    return llm
```

---

## Commit Conventions

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <short description>
```

| Type       | When to use                            |
|------------|----------------------------------------|
| `feat`     | New feature                            |
| `fix`      | Bug fix                                |
| `docs`     | Documentation only                     |
| `test`     | Adding or fixing tests                 |
| `refactor` | Code restructuring without behaviour change |
| `chore`    | Tooling, CI, dependencies              |
| `perf`     | Performance improvement                |

**Examples:**

```
feat(agent): add streaming support for LLM responses
fix(parser): handle empty action_input without crashing
docs(contributing): add branching strategy section
test(tool): add unit tests for retry logic
```

- Keep the subject line under 72 characters.
- Use the imperative mood: "add X", not "added X" or "adds X".
- Reference issues when relevant: `fix(parser): handle None response (closes #42)`.

---

## Pull Request Process

1. **Open an issue first** for non-trivial changes. Discuss the approach before building it.
2. Target the `dev` branch, not `main`.
3. Fill in the PR template completely — describe _what_ changed and _why_.
4. **CI must pass** — `Lint & Test` runs automatically on every PR; a failing check blocks merge.
5. **CODEOWNERS review required** — `@tnahddisttud` must approve before merge.
6. Stale approvals are dismissed automatically when new commits are pushed — re-request review after fixing feedback.
7. Squash-merge is preferred to keep `dev` history clean.

### PR checklist (include in your PR description)

```
- [ ] Targets the `dev` branch
- [ ] `ruff check` passes with no errors
- [ ] `pytest tests/` passes
- [ ] New behaviour is covered by tests
- [ ] Docstrings updated for changed public APIs
- [ ] CHANGELOG.md updated under `[Unreleased]`
```

---

## What We Accept

- Bug fixes with a failing test that now passes.
- Performance improvements with benchmarks.
- New tool utilities that add clear value.
- Documentation improvements, typo fixes, examples.
- Better test coverage.
- CI / tooling improvements.

## What We Don't Accept

- Breaking changes to the public API without prior discussion.
- New mandatory dependencies.
- Features that solve one person's very specific use-case without broader applicability.
- Code that makes `nanoagents` less nano — scope creep toward a full framework.

---

## Questions?

Open a [GitHub Discussion](https://github.com/codebasics-community/nanoagents/discussions) or reach out on the Codebasics Discord.
