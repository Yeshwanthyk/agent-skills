# Locations

- Skills source: `~/code/personal/agent-skills`, or `~/Documents/personal/agent-skills` on machines that keep repos there. Installed copies live in `~/.gitgud/skills`, linked into `~/.claude/skills` and `~/.pi/agent/skills`. After pushing, run `gitgud update --global` and `gitgud apply --global` from outside the repo; inside it, gitgud reads the working tree and can fail on stale frontmatter.
- Session logs: Claude Code, including T3 Code threads, in `~/.claude/projects/*/*.jsonl`; Pi in `~/.pi/agent/sessions/`.
- Pi models and defaults: `~/.pi/agent/settings.json`.
- Worktree seeding: `~/.local/bin/cowt` symlinks to the installed `~/.gitgud/skills/cowt/bin/cowt` (source: `skills/cowt/bin/cowt`), so it updates with `gitgud apply`, never from a working checkout. `cowt init <repo>` adds a marked block to that repo's own `post-checkout` (`.git/hooks`, or `.husky/` / `.vite-hooks/` beside their `_` runner), so every `git worktree add` from any tool gets copy-on-write `node_modules`. Set up in ky, oblong, scotty, ziggy. Undo per repo with `cowt uninit <repo>`; no global git config is involved.
