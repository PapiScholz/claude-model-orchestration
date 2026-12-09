---
name: audit-models
description: Use when the user asks which model their subagents really ran on, whether the Opus/Sonnet/Haiku routing is working, whether Opus is leaking into implementation or search work, or why usage limits drain fast. Counts subagent runs by agent type and model from the local Claude Code transcripts and flags runs that broke the routing rule.
---

# Audit which model each subagent ran on

Configuration is not evidence. A `model: haiku` line in an agent file says what you asked for; the transcript says what actually ran. This skill reads the transcripts.

## Run

The script sits next to this file, in `scripts/audit_models.py`. Use the skill's base directory shown when it loaded:

```bash
python3 -I "<skill base dir>/scripts/audit_models.py" --days 14
python3 -I "<skill base dir>/scripts/audit_models.py" --type Explore --days 30
python3 -I "<skill base dir>/scripts/audit_models.py" --model opus --show-prompts
```

Use `python` if `python3` is not available (Windows). The script is local and read-only. Transcript text is printed only with `--show-prompts`.

Agents that come from a plugin are recorded as `plugin:agent` (e.g. `model-orchestration:implementer`). `--type implementer` matches both the bare and the qualified name; the table below applies to either.

## Read the result against the rule

| Agent type | Expected model | A deviation means |
|---|---|---|
| `Explore` | haiku | Dispatched with an explicit `model:` that overrides the agent file, or the plugin's Explore did not replace the built-in one |
| `implementer` | sonnet | Dispatched with an explicit `model:` override |
| `general-purpose` / untyped on Opus | none (inherits the session) | Work that should have gone to `implementer`, unless it was a review |

Opus on review, adversarial checks and planning is the intended use, not a leak. Before calling something a leak, read its prompt (`--show-prompts`): implementation or search on Opus is a leak; a design or correctness review is not.

## Check the cause, not just the count

A deviation has two possible sources and they need different fixes:

1. **The agent file is not being used.** Test it: dispatch the agent with no `model` parameter and read the model in its transcript.
2. **The dispatcher passed `model:` explicitly.** The parent session's transcript shows the `Agent` tool call with its `model` field. The agent file is fine; the dispatching instruction is what to change.

Report counts, the verdict per row of the table above, and which of the two causes applies. Do not edit agent files or settings unless the user asks.
