---
name: openjarvis
description: Operate, configure, evaluate, and extend OpenJarvis — a local-first personal AI assistant backend with CLI (`jarvis`), evaluation suite (`openjarvis-eval`), FastAPI OpenAI-compatible server (`jarvis serve`), desktop GUI, MCP server support, SkillOrchestra multi-agent orchestration, Ollama + cloud model routing, and reusable TOML/Markdown skills. Use when setting up OpenJarvis, running local AI tasks/workflows/digests, managing MCP servers or skills, benchmarking models, or running `jarvis` / `openjarvis-eval` commands.
---

# OpenJarvis

OpenJarvis (`https://github.com/open-jarvis/openjarvis`) is a modular, local-first personal AI assistant framework supporting Ollama and cloud providers, persistent memory, scheduling, MCP servers, SkillOrchestra orchestration, a desktop app, and a comprehensive evaluation CLI.

## Installation & Portability

- **If `jarvis` is already on PATH:** invoke `jarvis ...` and `openjarvis-eval ...` directly.
- **From a source checkout via `uv`:** `uv run --directory <openjarvis_dir> jarvis ...`
- **Fresh install on another computer:**
  - Windows (PowerShell): `irm https://open-jarvis.github.io/OpenJarvis/install.ps1 | iex` (or clone + `uv sync --extra desktop` without `--group desktop-native` when MSVC Build Tools / Rust are absent; OpenJarvis automatically falls back to pure Python via `openjarvis/_rust_bridge.py`).
  - Linux / macOS: `curl -fsSL https://open-jarvis.github.io/OpenJarvis/install.sh | bash`
  - Prebuilt Desktop Release: download `OpenJarvis_*_x64-setup.exe` / `.dmg` / `.AppImage` from GitHub Releases (`https://github.com/open-jarvis/OpenJarvis/releases`).

## Configuration (`~/.openjarvis/config.toml`)

- Run `jarvis quickstart` or `jarvis init` to auto-detect hardware and generate `~/.openjarvis/config.toml`.
- Local-first default uses **Ollama**; if `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`, or `GEMINI_API_KEY` is set, `jarvis init` can configure cloud routing.
- Use `jarvis doctor` to verify runtime, models, memory, and optional native extensions.

## Core CLI Commands

| Command | Purpose |
|---|---|
| `jarvis --version` | Check installed OpenJarvis version |
| `jarvis doctor` | Diagnose environment, models, and backends |
| `jarvis init` / `jarvis quickstart` | Detect hardware and configure `~/.openjarvis/config.toml` |
| `jarvis ask "<prompt>"` | One-shot query |
| `jarvis chat` | Interactive multi-turn chat |
| `jarvis serve` | Start OpenAI-compatible FastAPI server (`http://127.0.0.1:8000`) |
| `jarvis start` / `status` / `stop` / `restart` | Manage background daemon |
| `jarvis gui` | Launch browser-based UI |
| `jarvis add` | Add an external MCP server configuration |
| `jarvis agents` / `operators` / `workflow` | Manage persistent agents, scheduled operators, and workflows |
| `jarvis model` / `host` | Manage or locally serve models |
| `jarvis connect` / `digest` / `research` | Connect local sources (Gmail, Obsidian, etc.) and run digests/deep research |
| `jarvis optimize skills` | Optimize skill descriptions/examples with DSPy or GEPA |
| `jarvis bench skills` | Benchmark skill configurations |
| `openjarvis-eval list` / `run` / `run-all` / `summarize` | Run and summarize evaluation suites |

## Skill Management & 20 Bundled Skills

CLI commands:
- `jarvis skill list` — list installed skills
- `jarvis skill info <name>` — inspect a skill
- `jarvis skill run <name> [-a key=value]` — run a skill
- `jarvis skill search <query>` — search the skill index
- `jarvis skill install <source>:<name>` — install from Hermes, OpenClaw, or GitHub
- `jarvis skill sync [<source>]` — bulk install/update skills

Bundled skill definitions (`src/openjarvis/skills/data/*.toml`):
- `topic-research`, `web-summarize`, `search-and-index`, `knowledge-extract`
- `code-lint`, `code-test-gen`, `security-scan`, `dependency-audit`
- `data-analyze`, `pdf-summarize`, `compare-docs`, `translate-doc`
- `daily-digest`, `meeting-notes`, `todo-from-notes`, `calendar-prep`, `email-draft`
- `file-organizer`, `file-deduplicator`, `backup-files`

## Notes & Safety

- Keep API keys in environment variables or `jarvis vault`; never commit secrets to git.
- Imported third-party skills skip `scripts/` by default; only pass `--with-scripts` after reviewing the scripts.
- Pure-Python mode works cleanly without MSVC/Rust (`RUST_AVAILABLE = False`); install the Rust extension only if native memory/security acceleration is needed.
