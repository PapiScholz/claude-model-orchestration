# model-orchestration

> Español: [README.es.md](README.es.md)

A Claude Code plugin for **routing work to the right model**: Opus decides, Sonnet implements, Haiku explores. It ships two subagents and a skill that checks, from your own transcripts, which model each subagent really ran on.

Opus is the best model for hard problems and the fastest way to burn a 5-hour usage window. Most of a session is not hard: reading files, locating code, typing out a change that was already decided. Sending that work to cheaper models keeps Opus quality where it matters and stretches the window. (The savings are the expected direction, not a measured guarantee: the only measurement here is a single task, see [A measured example](#a-measured-example).)

## The method

| Role | Model | Does |
|---|---|---|
| Main session | Opus | Plans, reviews the diff, decides |
| `implementer` subagent | Sonnet | Carries out an already-decided change |
| `Explore` subagent | Haiku | Reads and locates code, returns a conclusion |

Two details make it work:

1. **Name the Haiku agent `Explore`.** Claude Code's built-in Explore agent inherits the model of your session, so on Opus it reads files with Opus. An agent file named `Explore` with `model: haiku` takes its place.
2. **Do not pass `model:` when you dispatch it.** An explicit `model` on the `Agent` call overrides the agent file. If a dispatcher or a skill passes one, the Haiku in the file is never used.

## Install

```
/plugin marketplace add PapiScholz/claude-model-orchestration
/plugin install model-orchestration@claude-model-orchestration
```

**Required step for Explore.** The plugin alone does **not** replace the built-in Explore agent. Tested in a clean container (Claude Code 2.1.337, session on Sonnet, `Explore` dispatched with no `model`): with only the plugin installed the Explore ran on Sonnet, the session model; after copying `explore.md` to user scope it ran on Haiku. So copy the file to user scope:

```
cp agents/explore.md ~/.claude/agents/explore.md      # macOS / Linux
Copy-Item agents\explore.md $HOME\.claude\agents\     # PowerShell
```

After copying, the agent list shows `Explore` (user) and `model-orchestration:Explore` (plugin) with the same description. The plugin copy is redundant and costs a little fixed context; if that bothers you, keep only the user-scope `Explore` and disable or uninstall the plugin's copy, or skip the plugin and copy `agents/implementer.md` too.

## What the agents may and may not do

- `implementer` is instructed never to run `git add`, `git commit`, `git push` or destructive git operations: it writes and verifies code, and you decide what gets committed. If you want an agent that commits, this is not it.
- `Explore` is read-only by instruction, not by enforcement: it has `Bash` available (for `ls`, `git grep`, `rg`...) and its prompt tells it not to modify anything.

## Make Opus delegate

The agents only help if the main session uses them. Add this to your `CLAUDE.md` (user or project). The same text is in [`CLAUDE-snippet.md`](CLAUDE-snippet.md):

```markdown
## Delegation
- Implementing an approved plan or a task already decided: dispatch the `implementer` subagent (Sonnet), one dispatch per task. Do not use a general-purpose agent on the session model for it.
- Searching or reading many files to locate something: dispatch `Explore` (Haiku). Do not set `model` on that call.
- Opus plans, reviews the diff and decides. Design and correctness reviews are the legitimate use of Opus in a subagent.
```

## Verify it works: the `audit-models` skill

Configuration is not evidence: a `model: haiku` line says what you asked for, the transcript says what ran. The skill counts subagent runs by agent type and model from `~/.claude/projects/**/subagents/`, locally and read-only.

```
python3 skills/audit-models/scripts/audit_models.py --days 14
python3 skills/audit-models/scripts/audit_models.py --type Explore --days 30
python3 skills/audit-models/scripts/audit_models.py --model opus --show-prompts
```

Or ask Claude: "audit which model my subagents ran on". Standard library only, Python 3.9+ (on Windows use `python` if `python3` is not available).

Agents from a plugin are recorded as `plugin:agent` (for example `model-orchestration:implementer`). `--type implementer` matches both `implementer` and `model-orchestration:implementer`; pass the qualified name to see only the plugin's.

When a row deviates there are two causes with different fixes: the agent file is not being picked up, or the dispatcher passed an explicit `model`. The skill explains how to tell them apart.

## A measured example

One internal comparison on the same hidden-test task (14/14 passing in all three), cost in arbitrary units:

| Setup | Cost |
|---|---|
| Opus alone | 1.62 |
| Opus plans, `implementer` (Sonnet) writes | 1.07 |
| Sonnet alone | 0.77 |

It is a single task from one project, so treat it as an illustration of the direction, not a benchmark. Measure on your own work with the audit skill.

## Layout

```
.claude-plugin/plugin.json
agents/explore.md            Haiku, read-only search
agents/implementer.md        Sonnet, carries out a decided change
skills/audit-models/         verifies the routing from local transcripts
CLAUDE-snippet.md            delegation rules to paste into your CLAUDE.md
```

## License

MIT
