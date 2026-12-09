## Delegation
- Implementing an approved plan or a task already decided: dispatch the `implementer` subagent (Sonnet; listed as `model-orchestration:implementer` when installed from the plugin), one dispatch per task. Do not use a general-purpose agent on the session model for it.
- Searching or reading many files to locate something: dispatch `Explore` (Haiku). Do not set `model` on that call.
- Opus plans, reviews the diff and decides. Design and correctness reviews are the legitimate use of Opus in a subagent.
