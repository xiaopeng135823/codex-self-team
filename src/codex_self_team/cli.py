"""Command line interface: ``init`` scaffolds, ``doctor`` verifies."""

from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

from . import __version__, templates


def _plan(root: Path, models: dict[str, str]) -> dict[Path, str]:
    files: dict[Path, str] = {
        root / ".codex" / "config.toml": templates.config_toml(),
        root / ".ai-team" / "README.md": templates.ai_team_readme(),
        root / ".ai-team" / "tasks" / "_template.md": templates.task_card_template(),
        root / ".ai-team" / "review" / "test-report-template.md": templates.test_report_template(),
    }
    for role in templates.ROLES:
        files[root / ".codex" / "agents" / f"{role}.toml"] = templates.agent_toml(
            role, models[role], templates.DEFAULT_EFFORT[role]
        )
    return files


def cmd_init(args: argparse.Namespace) -> int:
    root = Path(args.path).resolve()
    models = {
        "planner": args.model_planner,
        "worker": args.model_worker,
        "tester": args.model_tester,
        "reviewer": args.model_reviewer,
    }
    files = _plan(root, models)

    existing = [p for p in files if p.exists()]
    if existing and not args.force:
        print("Refusing to overwrite existing files (use --force):", file=sys.stderr)
        for path in existing:
            print(f"  {path.relative_to(root)}", file=sys.stderr)
        return 1

    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"  wrote {path.relative_to(root)}")

    agents_md = root / "AGENTS.md"
    section = templates.agents_md_section()
    if agents_md.exists():
        if "## Codex self-team" not in agents_md.read_text(encoding="utf-8"):
            with agents_md.open("a", encoding="utf-8") as fh:
                fh.write(section)
            print("  appended team rules to AGENTS.md")
    else:
        agents_md.write_text("# AGENTS.md\n" + section, encoding="utf-8")
        print("  wrote AGENTS.md")

    print("\nDone. Next: open Codex in this repo and ask the planner for a task card.")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    root = Path(args.path).resolve()
    problems: list[str] = []

    config = root / ".codex" / "config.toml"
    if not config.exists():
        problems.append("missing .codex/config.toml (run: codex-self-team init)")
    else:
        try:
            data = tomllib.loads(config.read_text(encoding="utf-8"))
            if data.get("agents", {}).get("max_threads", 0) < 4:
                problems.append(".codex/config.toml: agents.max_threads should be >= 4")
        except tomllib.TOMLDecodeError as exc:
            problems.append(f".codex/config.toml does not parse: {exc}")

    for role in templates.ROLES:
        path = root / ".codex" / "agents" / f"{role}.toml"
        if not path.exists():
            problems.append(f"missing .codex/agents/{role}.toml")
            continue
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            problems.append(f".codex/agents/{role}.toml does not parse: {exc}")
            continue
        if data.get("name") != role:
            problems.append(f".codex/agents/{role}.toml: name != {role!r}")
        if role == "reviewer" and data.get("sandbox_mode") != "read-only":
            problems.append("reviewer must stay read-only (sandbox_mode)")

    for rel in (".ai-team/README.md", ".ai-team/tasks/_template.md"):
        if not (root / rel).exists():
            problems.append(f"missing {rel}")

    if problems:
        print("doctor found problems:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("doctor: team scaffold looks good.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="codex-self-team",
        description="Scaffold a four-role Codex agent team in any repository.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="write .codex/agents, .ai-team and AGENTS.md rules")
    p_init.add_argument("path", nargs="?", default=".", help="target repo (default: .)")
    p_init.add_argument("--force", action="store_true", help="overwrite existing scaffold files")
    for role in templates.ROLES:
        p_init.add_argument(
            f"--model-{role}",
            default="gpt-5-codex",
            help=f"model name for the {role} role (default: %(default)s)",
        )
    p_init.set_defaults(func=cmd_init)

    p_doctor = sub.add_parser("doctor", help="verify an existing scaffold")
    p_doctor.add_argument("path", nargs="?", default=".", help="target repo (default: .)")
    p_doctor.set_defaults(func=cmd_doctor)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
