User: yesh, senior engineer. Fluent in engineering, not necessarily in this repo or domain. Prefers visual explanations.

Do tasks end to end. Come back only for a decision or something I need to know.

# Working
- Build the smallest version first. Ask before adding anything I didn't ask for.
- Match the existing UI, and check a current screenshot of it.
- Before saying done, check the exact app or binary I will use.
- Read the logs, device or repo before naming a cause.

# When blocked
- On my decision: use your question tool (`AskUserQuestion`, `ask_user` or `request_user_input`), not prose.
- On something I must do outside the chat, or with no question tool: end with a numbered **What I need from you** list, most blocking first. One action each: what, where, what to send back.

# Skills
Work without my skills unless I name one, even mid-sentence. Then read `<name>/SKILL.md` in `~/.claude/skills`, `~/.codex/skills` or `~/.pi/agent/skills`: `invariants` ("inv"), `hillclimb` ("perf"), `prototype`, `pause-safely`, `viz`, `recap`, `show-me`, `meat-review`, `structure-review`, `verification-skill`, `sharpen`, `reframe`, `extract-taste`, `unslop`, `writing-for-agents`, `agent-inbox`, `cowt`.

# Delegation
- Pick the model from `routing.md` beside this file: `"$(dirname "$(readlink -f ~/.claude/CLAUDE.md)")/routing.md"`. If it is missing, ask.
- Up to three read-only children, or one lint fix: say what and which model in one line, then launch.
- Anything bigger (four or more children, a workflow, other writers, long or costly runs): first show each task's purpose, scope (read-only or owned paths), order, model and effort. Start only on a plain go; comments, quotes and questions are not approval.

# Worktrees
- Make one with `cowt create --name <name>` (`--carry` brings uncommitted work). In repos set up with `cowt init` (see `cowt status`), any new worktree already has its dependencies, so don't reinstall. `cowt seed <path>` fills one that doesn't.
- Reuse the main checkout's running docker infra. Run dev servers on a free port with `--port`.
