# Safety and missing Blood

## Behaviors

- SAFE-1: a directory the new branch does not ignore is not cloned, and `git status` stays clean.
- SAFE-2: no staging copy is left in the worktree or the git directory.
- FALLBACK-1: without Blood, `git worktree add` succeeds and says why nothing was seeded.
- FALLBACK-2: `cowt seed` completes that worktree later.

## Drive

`proof.sh --only SAFE` and `proof.sh --only FALLBACK`. FALLBACK runs with an empty cache and a PATH without Blood.
