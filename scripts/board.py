#!/usr/bin/env python3
"""Writes the feature board into agents/AGENTS.md, from the skills, plugins and MCP servers.

Run it after adding or removing one. With --check, only tells if the board is out of date.
"""

import json
import re
import sys
from pathlib import Path

AGENTS = Path(__file__).resolve().parent.parent / "agents"
START, END = "<!-- board:start -->", "<!-- board:end -->"


def frontmatter(skill: Path) -> dict[str, str]:
    block = skill.read_text(encoding="utf-8").split("---", 2)[1]
    fields = {}
    key = ""
    for line in block.strip().splitlines():
        if line[:1].isspace():  # a value written over several lines
            fields[key] = f"{fields[key]} {line.strip()}".strip()
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        if value in (">", ">-", "|", "|-"):
            value = ""
        elif value.startswith('"') and value.endswith('"'):
            value = json.loads(value)
        elif value.startswith("'") and value.endswith("'"):
            value = value[1:-1].replace("''", "'")
        fields[key] = value
    return fields


def sentences(text: str) -> list[str]:
    return re.split(r"(?<=\.)\s+(?=[A-Z])", text)


def opencode_config() -> tuple[str, dict]:
    """The text of opencode.jsonc, and what it says."""
    text = (AGENTS / "opencode.jsonc").read_text(encoding="utf-8")
    return text, json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE))


def denied_skills() -> set[str]:
    """Skills the config turns off: the board must not tell the model to load them."""
    rules = opencode_config()[1].get("permissions", [])
    return {r["resource"] for r in rules if r["action"] == "skill" and r["effect"] == "deny"}


def opencode_extras() -> dict[str, list[str]]:
    """One line per plugin and MCP server, from its comment in opencode.jsonc."""
    text, config = opencode_config()
    names = {
        "plugin": [re.match(r"@?[^@]+", spec)[0] for spec in config.get("plugins", [])],
        "mcp": list(config["mcp"]["servers"]),
    }
    lines = {}
    for kind, listed in names.items():
        described = dict(re.findall(rf"^\s*// {kind} (\S+): (.+)$", text, re.MULTILINE))
        missing = [name for name in listed if name not in described]
        if missing:
            sys.exit(
                f"opencode.jsonc: add a '// {kind} <name>: <use>' line for {', '.join(missing)}"
            )
        lines[kind] = [f"- `{name}`: {described[name]}" for name in listed]
    return lines


def board() -> str:
    principles, automatic, on_request = [], [], []
    denied = denied_skills()
    for skill in sorted((AGENTS / "skills").glob("*/SKILL.md")):
        if skill.parent.name in denied:
            continue
        fields = frontmatter(skill)
        summary, *rest = sentences(fields["description"])
        line = f"- `{skill.parent.name}`: {summary}"
        if skill.parent.name.startswith("principle-"):
            principles.append(line)
        elif fields.get("disable-model-invocation") == "true":
            on_request.append(line)
        else:  # the model picks these itself, so it also needs to know when
            when = next((s for s in rest if s.startswith("Use ")), "")
            automatic.append(f"{line} {when}".rstrip())
    extras = opencode_extras()
    return "\n".join(
        [
            START,
            "# Feature board",
            "",
            "Everything you can use here. To load a skill, use the skill tool or read",
            "`~/.config/opencode/skills/<name>/SKILL.md`.",
            "",
            "## MCP servers",
            "",
            *extras["mcp"],
            "",
            "## Plugins",
            "",
            "Load their skills with the skill tool.",
            "",
            *extras["plugin"],
            "",
            "## Principles",
            "",
            "Before acting, load each one whose condition matches your task.",
            "",
            *principles,
            "",
            "## Skills for the task",
            "",
            "Load each one that matches your task, without being asked. A project may turn one off:",
            "if the skill tool refuses it, continue without it.",
            "",
            *automatic,
            "",
            "## Skills on request",
            "",
            "Load one when the user asks for it, by name or in words. You may suggest one.",
            "",
            *on_request,
            END,
        ]
    )


def main() -> None:
    target = AGENTS / "AGENTS.md"
    current = target.read_text(encoding="utf-8")
    pattern = re.compile(f"{re.escape(START)}.*?{re.escape(END)}", re.DOTALL)
    if not pattern.search(current):
        sys.exit(f"{target}: markers {START} and {END} not found")
    updated = pattern.sub(lambda _: board(), current)
    if "--check" in sys.argv[1:]:
        if updated != current:
            sys.exit("Feature board out of date: run scripts/board.py")
    else:
        target.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
