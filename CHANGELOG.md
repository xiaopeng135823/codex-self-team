# Changelog

## 0.1.0 — 2026-12-13

- Initial release.
- `codex-self-team init` scaffolds `.codex/agents/` (planner / worker /
  tester / reviewer), `.codex/config.toml`, the `.ai-team/` coordination
  layer, and team rules in `AGENTS.md`.
- Per-role model selection via `--model-<role>` flags.
- `codex-self-team doctor` verifies an existing scaffold, including that
  the reviewer stays read-only.
