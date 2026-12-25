# Python virtual environments

A worktree gets a `.venv` that runs the worktree's code. A plain copy would run main's.

## Behaviors

- PYTHON-1: a virtual environment is cloned by default.
- PYTHON-2: its scripts, `activate`, `.pth` files, links and `direct_url.json` name the worktree.
- PYTHON-3: a path that only starts like the checkout's, a binary, and file modes are untouched.
- PYTHON-4: the donor is not modified.
- PYTHON-5: a donor that was itself copied without repair is still repaired.
- PYTHON-6: node and Python each follow their own lockfile.
- PYTHON-7: `copy.python = false` skips it.
- PYTHON-8: a path too long for a `#!` line gets a `/bin/sh` one.
- PYTHON-9: in a real uv project, the installed command runs the worktree's code. SKIPs without `uv`.

## Drive

`proof.sh --only PYTHON`. All but PYTHON-9 use a hand-made environment, so they need no network.

## Proof

File contents and links read from the cloned environment. PYTHON-9 runs the command and reads the module path it prints.
