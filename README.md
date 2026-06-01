![claude-ops-agents banner](assets/banner.svg)

# claude-ops-agents

**Six single-focus Claude Code subagents for verifying changes to code, network, and Intune -- built to Anthropic's subagent best practices, with a validator that proves the agent files conform.**

[![ci](https://github.com/aharwelik/claude-ops-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/aharwelik/claude-ops-agents/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#design)

Keywords: Claude Code, subagents, Claude Agent SDK, AI agents, agent best practices, code review agent, verification agent, proof-carrying operations, Intune, network automation, DevSecOps, Claude Opus 4.8.

---

## What this is

A pack of Claude Code subagents (Markdown files with YAML frontmatter, the format
Anthropic documents for `.claude/agents/`) that each do one verification job, plus
a small validator that checks every agent file follows the documented design
rules. The agents drive the rest of the
[proof-carrying-ops suite](https://github.com/aharwelik/proof-carrying-ops).

## The agents

| Agent | Single job | Tools |
| --- | --- | --- |
| `proof-gate` | Fresh-context verifier: confirm the change carries a trustworthy receipt; flag only correctness/requirement gaps | Read, Grep, Bash |
| `blast-radius-auditor` | Score a diff's reach before merge | Read, Grep, Glob, Bash |
| `change-reverser` | Produce a concrete rollback plan (reversibility) | Read, Grep, Bash |
| `import-verifier` | Catch hallucinated and typosquatted imports | Read, Bash, Grep |
| `netconfig-verifier` | Validate an AI-generated network config before it touches a device | Read, Bash |
| `intune-conflict-judge` | Find real Intune conflicts across all policy types | Read, Bash |

## Built to the documented best practices

Anthropic's Claude Code and Agent SDK guidance is explicit about what makes a
subagent effective. Every agent here follows it, and the validator enforces it:

- **Single, clear focus** with an **action-oriented description** that says when
  to delegate to it.
- **Tools scoped intentionally** -- each agent lists exactly the tools it needs,
  because omitting the list implicitly grants all tools.
- **Demonstrate, do not assert** -- each body tells the agent to show the command
  it ran and the output, so its result can be trusted without redoing the work.
- **Fresh-context verification** -- `proof-gate` is the independent reviewer that
  grades work it did not produce, and is told to flag only gaps that affect
  correctness or the requirements, not to chase every nit.

## Install the agents

```bash
git clone https://github.com/aharwelik/claude-ops-agents
mkdir -p ~/.claude/agents
cp claude-ops-agents/agents/*.md ~/.claude/agents/
```

Then delegate explicitly, for example: "Use the blast-radius-auditor subagent to
review this diff", or "Use proof-gate to verify this change is done."

## Validate agent files

The validator checks any directory of agent definitions against the rules above:

```bash
python -m claudeops validate agents
```

```
[OK] agents/blast-radius-auditor.md
[OK] agents/change-reverser.md
...
6 agent(s), 0 error(s).
```

Exit code is `1` if any agent file is missing frontmatter, a required key, an
explicit tools list, or an adequate body. Use it in CI on your own
`.claude/agents/` directory.

## Theory

These agents operationalize the proof-carrying-ops model: `change-reverser`
produces the rollback (Reversibility), `blast-radius-auditor` measures reach
(Blast Radius), `import-verifier`, `intune-conflict-judge`, and
`netconfig-verifier` normalize and resolve identity per domain (Identity
Normalization), and `proof-gate` is the verification step that accepts only a
trustworthy receipt.

## Honesty boundary

The validator checks the structure and conformance of agent definition files, not
the runtime quality of the agents. The agents reference the suite tools by their
documented commands; install those tools for the agents to run them.

## Design

Standard library only, tested on Python 3.10 through 3.13, no-emoji guard in CI.

## Author

Anthony Harwelik -- aharwelik@gmail.com -- https://github.com/aharwelik

## License

MIT. See [LICENSE](LICENSE).
