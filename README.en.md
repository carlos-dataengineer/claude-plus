<div align="center">

<img src="assets/hero.svg" alt="Claude+: Sonnet executes, Opus advises, Haiku explores" width="100%"/>

**Spend fewer tokens. Keep the quality. No magic: just what Anthropic's official documentation recommends, organized, verifiable and ready to copy.**

[![License: MIT](https://img.shields.io/badge/license-MIT-14b8a6?style=for-the-badge)](LICENSE)
[![Based on official docs](https://img.shields.io/badge/based%20on-official%20Anthropic%20docs-4f46e5?style=for-the-badge)](Documenta%C3%A7%C3%A3o%20de%20Uso/README.md)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-f59e0b?style=for-the-badge)](CONTRIBUTING.md)

[Português](README.md)

</div>

---

> The main documentation (README, guides, references) is written in Brazilian Portuguese. This page is a short English summary.

## Where each rule applies (v2)

- **Claude Code:** Opus is fixed. At the start of each new task a short message recommends a model by difficulty (simple → Haiku, medium → Sonnet, complex → Opus) and you choose; Sonnet or Haiku run as a subagent and report back to Opus. No advisor.
- **Chat and Cowork:** Anthropic's documented method (Sonnet executes, Opus advises, Haiku in subagents), guided by the skill.

## The idea

Using the strongest model for everything is expensive and slow. Using the cheapest one fails exactly on the decisions that matter. Anthropic documents a third path, the **advisor strategy**: don't pick a model, pick a role for each one.

| Role | Model | Does | Does not |
|---|---|---|---|
| **Executor** | Sonnet | Writes and runs code, iterates with tools, **decides when to ask for help** | Never burns Opus on routine steps |
| **Advisor** | Opus | Reads the whole conversation and returns a plan, a correction or a stop signal | Does not call tools or talk to the user |
| **Subagents** | Haiku (Sonnet where needed) | Search and read files, run tests, return **only a summary** | Cannot see the conversation history |

<div align="center">
<img src="assets/arquitetura.svg" alt="Three-layer architecture" width="92%"/>
</div>

## Quick start

```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash
```

This installs the `eficiencia-plus` and `painel-plus` skills, three subagents, the default rule in `~/.claude/CLAUDE.md` and generates the token dashboard. Add `--settings` (bash) or `$env:CLAUDE_PLUS_SETTINGS='1'` (PowerShell) to pin Opus (`"model": "opus"`) and remove the v1 keys, with a backup.

Then open a new Claude Code session. Check with `/model`, `/usage` and `/painel-plus` (opens the token dashboard).

## Token dashboard

Built from your local Claude Code logs (numbers only: tokens, model, date, subagent type; never conversation text or project names). It shows a live flow of tokens between you, the executor, the advisor, subagents and the cache; distribution by role and model; daily timeline and cache hit rate; advisor calls; which model each subagent ran on; configuration alerts; and a savings checklist.

## Gotchas that cost money

1. **Subagents do not run on Haiku by default.** Explore uses the main conversation's model. Set `model: haiku` or `CLAUDE_CODE_SUBAGENT_MODEL`. Note that `CLAUDE_CODE_SUBAGENT_MODEL` applies to **every** subagent without `model:`, including your own.
2. **You cannot cap or force advisor calls** in Claude Code. The executor decides; you steer through the prompt.
3. **Haiku can call the advisor but cannot be one**, and the advisor must rank at least as high as the main model.
4. **Switching models mid-task invalidates the prompt cache**, because each model has its own cache. Toggling `/advisor` does not.
5. If the API refuses a model pairing, Claude Code **silently** retries without the advisor.

## Sources and disclaimer

Everything derives from Anthropic's official pages (see the list in [README.md](README.md#-fontes-oficiais)). Versions and aliases change quickly: re-check the originals before citing a version number. Benchmarks are Anthropic's and depend on the task.

This is an **independent, unofficial** project, not affiliated with Anthropic. "Claude", "Sonnet", "Opus" and "Haiku" are trademarks of their respective owners. Released under the [MIT License](LICENSE).
