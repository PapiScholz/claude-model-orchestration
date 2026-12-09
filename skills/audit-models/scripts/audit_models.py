#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Count Claude Code subagent runs by (agent type, model).

Reads the subagent transcripts Claude Code keeps under
<claude-dir>/projects/**/subagents/agent-*.jsonl and reports which model each
subagent really ran on. Local and read-only: nothing is sent anywhere and no
transcript text is printed unless you ask for it (--show-prompts).

Usage:
  python audit_models.py                 # last 14 days, summary
  python audit_models.py --days 30
  python audit_models.py --type Explore  # only one agent type; also matches plugin:Explore
  python audit_models.py --model opus    # only runs whose model contains "opus"
  python audit_models.py --show-prompts  # add the first 100 chars of each run's prompt
"""
import argparse
import collections
import datetime
import json
import os
import sys
from pathlib import Path


def long_path(p: Path) -> str:
    """Windows: bypass the 260-char limit; elsewhere return the path as is."""
    s = str(p.resolve())
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def type_matches(agent_type: str, wanted: str) -> bool:
    """Plugin agents are registered as "plugin:agent"; accept the bare name too."""
    return agent_type == wanted or agent_type.endswith(":" + wanted)


def read_run(path: Path):
    """Return (agent_type, description, model, first_prompt) for one transcript."""
    agent_type = description = None
    meta = path.with_suffix(".meta.json")
    if meta.exists():
        try:
            with open(long_path(meta), encoding="utf-8") as fh:
                data = json.load(fh)
            agent_type = data.get("agentType")
            description = data.get("description")
        except (OSError, ValueError):
            pass
    model = None
    first = ""
    try:
        with open(long_path(path), encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                msg = entry.get("message") or {}
                if not first and entry.get("type") == "user":
                    content = msg.get("content")
                    first = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
                if not model and msg.get("model"):
                    model = msg["model"]
                if model and first:
                    break
    except OSError:
        return None
    return agent_type, description, model, first


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--claude-dir", default=os.path.expanduser("~/.claude"), help="Claude Code config dir")
    ap.add_argument("--days", type=int, default=14, help="look back this many days (default 14)")
    ap.add_argument("--type", dest="agent_type", help="only this agent type (e.g. Explore, implementer); a bare name also matches plugin-qualified ones (model-orchestration:Explore)")
    ap.add_argument("--model", help="only runs whose model contains this text (e.g. opus)")
    ap.add_argument("--show-prompts", action="store_true", help="print the start of each run's prompt")
    args = ap.parse_args()

    root = Path(args.claude_dir) / "projects"
    if not root.is_dir():
        print(f"No transcripts found: {root} does not exist.", file=sys.stderr)
        return 1

    cutoff = datetime.datetime.now().timestamp() - args.days * 86400
    counts = collections.Counter()
    per_day = collections.defaultdict(collections.Counter)
    rows = []
    scanned = 0

    for path in root.glob("**/subagents/agent-*.jsonl"):
        try:
            mtime = os.path.getmtime(long_path(path))
        except OSError:
            continue
        if mtime < cutoff:
            continue
        run = read_run(path)
        if run is None:
            continue
        agent_type, description, model, first = run
        scanned += 1
        agent_type = agent_type or "(untyped)"
        model = model or "(unknown)"
        if args.agent_type and not type_matches(agent_type, args.agent_type):
            continue
        if args.model and args.model.lower() not in model.lower():
            continue
        day = datetime.date.fromtimestamp(mtime).isoformat()
        counts[(agent_type, model)] += 1
        per_day[day][model] += 1
        rows.append((day, agent_type, model, description or "", first))

    print(f"Subagent runs scanned (last {args.days} days): {scanned}; matching: {sum(counts.values())}\n")
    print("By agent type and model:")
    for (agent_type, model), n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {n:5d}  {agent_type:28s} {model}")
    print("\nBy day:")
    for day in sorted(per_day, reverse=True):
        parts = ", ".join(f"{m}: {n}" for m, n in per_day[day].most_common())
        print(f"  {day}  {parts}")
    if args.show_prompts:
        print("\nRuns:")
        for day, agent_type, model, description, first in sorted(rows, reverse=True):
            snippet = first.replace("\n", " ")[:100]
            print(f"  {day} {agent_type} {model} | {description} | {snippet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
