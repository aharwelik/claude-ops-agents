"""claude-ops-agents

A small library that validates Claude Code subagent definition files against the
design rules Anthropic documents for effective subagents, plus the pack of
agents in this repo.

The rules enforced (from Anthropic's Claude Code best practices and the
subagents guidance):
  - each subagent has a single, clear focus with an action-oriented description
    (so the orchestrator knows when to delegate to it);
  - tool access is scoped intentionally (omitting tools implicitly grants all,
    so we require an explicit, non-empty tools list);
  - the body tells the agent to demonstrate, not assert (show evidence: the
    command run and its output), which is the property that lets you trust a
    subagent's result without re-doing its work.

This module is the validator. The agent definitions live in agents/.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass

__all__ = ["parse_frontmatter", "validate_agent_text", "validate_file", "validate_dir", "AgentReport"]

REQUIRED_KEYS = ("name", "description")
SCOPING_KEY = "tools"

ACTION_HINTS = (
    "use ", "review", "check", "validate", "verify", "produce", "find", "score",
    "generate", "analyze", "audit", "roll back", "detect", "explain", "judge",
)
EVIDENCE_HINTS = ("evidence", "demonstrate", "show the", "command", "output", "receipt", "exit code")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Parse leading YAML-style frontmatter. Returns (meta, body).

    Deliberately tiny: supports `key: value` lines between two `---` fences,
    which is all a Claude Code agent header needs. No external YAML dependency.
    """
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    meta: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.strip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
    body = "\n".join(lines[end + 1:]).strip()
    return meta, body


@dataclass
class AgentReport:
    path: str
    errors: list[str]
    warnings: list[str]

    @property
    def ok(self) -> bool:
        return not self.errors


def validate_agent_text(text: str, stem: str | None = None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    meta, body = parse_frontmatter(text)

    if not meta:
        errors.append("missing YAML frontmatter (--- block)")
        return errors, warnings

    for key in REQUIRED_KEYS:
        if not meta.get(key):
            errors.append(f"frontmatter missing required key '{key}'")

    name = meta.get("name", "")
    if stem and name and name != stem:
        errors.append(f"name '{name}' does not match filename '{stem}'")

    desc = meta.get("description", "")
    if desc:
        if len(desc) < 25:
            errors.append("description is too short to guide delegation (single, clear focus)")
        if not any(h in desc.lower() for h in ACTION_HINTS):
            warnings.append("description is not clearly action-oriented (say when to Use it)")

    if not meta.get(SCOPING_KEY):
        errors.append("tools must be listed explicitly (omitting tools grants ALL tools)")

    if len(body) < 100:
        errors.append("body is too short to be a useful agent prompt")
    if not any(h in body.lower() for h in EVIDENCE_HINTS):
        warnings.append("body should tell the agent to show evidence, not assert success")

    return errors, warnings


def validate_file(path: str) -> AgentReport:
    stem = os.path.splitext(os.path.basename(path))[0]
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        return AgentReport(path, [f"could not read file: {exc}"], [])
    errors, warnings = validate_agent_text(text, stem)
    return AgentReport(path, errors, warnings)


def validate_dir(directory: str) -> list[AgentReport]:
    reports: list[AgentReport] = []
    if not os.path.isdir(directory):
        return reports
    for name in sorted(os.listdir(directory)):
        if name.endswith(".md"):
            reports.append(validate_file(os.path.join(directory, name)))
    return reports
