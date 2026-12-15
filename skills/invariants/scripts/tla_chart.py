#!/usr/bin/env python3
"""Model-check a TLA+ spec with everystate and/or a Spock spec, and tie them together in one pipeline.

  tla_chart.py run SPEC.tla [--config C.cfg] [--chart ui] [--viz CHART.viz] [--fix FIXED.cfg]
                            [--require-rule NAME ...] [-o OUT.viz] [--timeout 300] [--graph-limit 20000]
  tla_chart.py pipeline SPEC.tla --spock SPEC.spock [--config C.cfg] [--fix FIXED.cfg]
                            [--spock-model M] [--spock-fix F] [--spock-prove P]
                            [--require-rule NAME ...] [--viz CHART.viz] [--action-map S=T ...] [--fields f1,f2]
                            [--trace BAD.jsonl] [--good-trace GOOD.jsonl]
  tla_chart.py bridge SPEC.spock SPEC.tla [--model M] [--config C.cfg] [--fix FIXED.cfg]
                            [--action-map S=T ...] [--fields f1,f2] [-o TRACE.jsonl]
  tla_chart.py conform TRACE.jsonl SPEC.tla [--config C.cfg] [everystate conform options]
  tla_chart.py types SPEC.tla [--config C.cfg] [-o SPEC.types.ts]
  tla_chart.py log TRACE.txt [--chart ui]      read a TLC-format trace printed elsewhere
  tla_chart.py engine [--spock | --all]        print the pinned everystate and/or spock binary, caching once

`run` checks every rule in the config (the current code): each INVARIANT, deadlock unless the config turns
it off, and each PROPERTY. When a rule breaks it prints the shortest counterexample, drops that rule and
reruns, so one bug does not hide the next. With --fix it checks the fixed config the same way.

With --viz it compares the model with the chart drawn before modeling, on the full state graph: whether
each named story can happen along its drawn path, which steps the model takes that the chart has no arrow
for, which arrows the model never takes, and which nodes it never reaches. It writes OUT.viz, the same
chart with each story marked: plain = works, `!` path = counterexample or undrawn step, `+` = works only
after the fix, `?` on the leaf = never reached along the drawn path.

`conform` checks a JSON-lines log of the real code against the spec (exit 0 conforms, 20 does not, 12 the
spec allows the run but it breaks an invariant). `types` writes TypeScript types for those log lines and for
each variable's values, derived from the spec's reachable states, so the compiler catches code-spec drift.

everystate searches breadth-first on one thread, so a counterexample is the same on every run.
Exit 0 when every rule of the final model holds, 1 when one breaks, 2 on an error or a rule left unchecked,
3 when the engine cannot be built (no cargo or git, or offline): it prints SETUP NEEDED with the fix.
Conventions (chart variable, `state:` and `fails:` lines): ../references/model-checkers.md.
"""
import argparse
import collections
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

VERSION = "7"  # bump on a behavior change; a verify skill that copies this file records it
ES_REPO = "https://github.com/mattzcarey/everystate"
ES_COMMIT = "e89e0c57b6edce0baa0879da4561049cced9deaf"
ES_VERSION = "0.4.12"
ENGINE = f"everystate {ES_VERSION} ({ES_COMMIT[:7]})"
SPOCK_VERSION = "0.18.0"
SPOCK_ENGINE = f"spock {SPOCK_VERSION}"
SPOCK_RELEASE = f"https://github.com/leostera/spock/releases/download/v{SPOCK_VERSION}"
SPOCK_ASSETS = {
    ("darwin", "arm64"): ("spock-aarch64-apple-darwin.tar.gz", "cb3fd0a39edd98c1d041ace0ef5afedc836e6079f7145d88aea2ce55d37ec4c0"),
    ("darwin", "x86_64"): ("spock-x86_64-apple-darwin.tar.gz", "ba2502f7e40ccceae4c48b4b1503f4e3addae9ec8d038f0e507ed60f7f79dab5"),
    ("linux", "aarch64"): ("spock-aarch64-unknown-linux-musl.tar.gz", "a376ca271aed22c96e4f0fa9ac8600385dcd2c19b7c4e568f46ba27d8978a972"),
    ("linux", "arm64"): ("spock-aarch64-unknown-linux-musl.tar.gz", "a376ca271aed22c96e4f0fa9ac8600385dcd2c19b7c4e568f46ba27d8978a972"),
    ("linux", "x86_64"): ("spock-x86_64-unknown-linux-musl.tar.gz", "f7ae5ca79a7386361ebc39b60920ed438e6a8679867cfeaae2e8efba856f08ee"),
    ("win32", "amd64"): ("spock-x86_64-pc-windows-msvc.zip", "371fd5cbea2efc034c9e9fc773af25d9eec06112af49e1ed5d7312880ed23e92"),
    ("win32", "x86_64"): ("spock-x86_64-pc-windows-msvc.zip", "371fd5cbea2efc034c9e9fc773af25d9eec06112af49e1ed5d7312880ed23e92"),
}
HERE = os.path.dirname(os.path.abspath(__file__))
VIZ_PY = os.path.join(HERE, "..", "..", "viz", "scripts", "viz.py")
EXIT = {0: "clean", 10: "assumption violated", 11: "deadlock", 12: "invariant violated",
        13: "temporal property violated", 14: "assertion failed", 75: "spec evaluation failed",
        76: "invariant evaluation failed", 77: "temporal evaluation failed", 150: "spec parse error",
        151: "config parse error", 152: "state space too large", 153: "system error", 255: "error"}
CFG_KEYS = ("CONSTANTS", "CONSTANT", "INIT", "NEXT", "SPECIFICATION", "INVARIANTS", "INVARIANT", "PROPERTIES",
            "PROPERTY", "CONSTRAINTS", "CONSTRAINT", "ACTION_CONSTRAINTS", "ACTION_CONSTRAINT", "SYMMETRY", "VIEW",
            "ALIAS", "POSTCONDITION", "CHECK_DEADLOCK")
RULE_KEYS = ("INVARIANT", "INVARIANTS", "PROPERTY", "PROPERTIES", "CHECK_DEADLOCK")
DEADLOCK = "deadlock"


# ---------- setup ----------

SETUP_EXIT = 3
RUST_FIX = "curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh   (or https://rustup.rs)"
GIT_FIX = {"darwin": "xcode-select --install"}.get(sys.platform, "sudo apt-get install -y git")


def setup_needed(what, fix):
    print(f"SETUP NEEDED: {what}\n  fix: {fix}\n  agent: tell the user what is missing and ask whether to set it up"
          " for them; run the fix only after they say yes, then rerun this command.", file=sys.stderr)
    sys.exit(SETUP_EXIT)


# ---------- engine ----------

def engine_path():
    """The pinned everystate binary: $EVERYSTATE, or a build of ES_COMMIT cached under ~/.cache/everystate."""
    if os.environ.get("EVERYSTATE"):
        binary = shutil.which(os.environ["EVERYSTATE"])
        if binary:
            version = subprocess.run([binary, "--version"], capture_output=True, text=True)
            if version.returncode == 0 and version.stdout.strip() == f"everystate {ES_VERSION}":
                return os.path.abspath(binary)
        setup_needed(f"EVERYSTATE must point to everystate {ES_VERSION}.",
                     "unset EVERYSTATE to build the pinned release, or point it to the matching executable")
    cache = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "everystate", ES_COMMIT[:12])
    binary = os.path.join(cache, "everystate.exe" if sys.platform == "win32" else "everystate")
    if os.path.exists(binary):
        return binary
    for tool, fix in (("git", GIT_FIX), ("cargo", RUST_FIX)):
        if not shutil.which(tool):
            setup_needed(f"`{tool}` is not installed; everystate {ES_COMMIT[:7]} is built from source once.", fix)
    src = os.path.join(cache, "src")
    shutil.rmtree(src, ignore_errors=True)
    os.makedirs(src)
    print(f"building everystate {ES_COMMIT[:7]} -> {binary} (once, about a minute)", file=sys.stderr)
    for cmd in (["git", "init", "-q"], ["git", "fetch", "-q", "--depth", "1", ES_REPO, ES_COMMIT]):
        p = subprocess.run(cmd, cwd=src, capture_output=True, text=True)
        if p.returncode:
            setup_needed(f"cannot fetch {ES_REPO} at {ES_COMMIT[:7]} ({tail(p.stderr, 1)}); offline, or GitHub is blocked.",
                         f"rerun where there is network, or build that commit yourself and set EVERYSTATE=/path/to/everystate")
    for cmd in (["git", "checkout", "-q", "FETCH_HEAD"], ["cargo", "build", "--release", "--locked", "--quiet"]):
        p = subprocess.run(cmd, cwd=src, capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"everystate build failed at `{' '.join(cmd)}`:\n{tail(p.stderr)}")
    shutil.copy2(os.path.join(src, "target", "release", os.path.basename(binary)), binary + ".part")
    os.replace(binary + ".part", binary)
    shutil.rmtree(src, ignore_errors=True)
    return binary


def es_cmd(es, lib=None, main="tlc2.TLC"):
    """everystate's command line; with lib, its TLC-compatible form, the only one that takes a module library."""
    return [es, "java", f"-DTLA-Library={lib}", main] if lib else [es]


def spock_path():
    """The pinned spock binary: $SPOCK, cached release under ~/.cache/spock, PATH, or downloaded once."""
    if os.environ.get("SPOCK"):
        binary = shutil.which(os.environ["SPOCK"])
        if binary:
            version = subprocess.run([binary, "--version"], capture_output=True, text=True)
            if version.returncode == 0 and version.stdout.strip() == SPOCK_ENGINE:
                return os.path.abspath(binary)
        setup_needed(f"SPOCK must point to {SPOCK_ENGINE}.",
                     "unset SPOCK to fetch the pinned release, or point it to the matching executable")
    cache = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"),
                         "spock", f"v{SPOCK_VERSION}")
    exe = "spock.exe" if sys.platform == "win32" else "spock"
    binary = os.path.join(cache, exe)
    if os.path.exists(binary):
        return binary
    on_path = shutil.which("spock")
    if on_path:
        version = subprocess.run([on_path, "--version"], capture_output=True, text=True)
        if version.returncode == 0 and version.stdout.strip() == SPOCK_ENGINE:
            return os.path.abspath(on_path)
    plat = (sys.platform, platform.machine().lower())
    asset_info = SPOCK_ASSETS.get(plat)
    if not asset_info:
        setup_needed(f"no prebuilt {SPOCK_ENGINE} archive for {plat[0]}/{plat[1]}.",
                     f"build spock v{SPOCK_VERSION} from https://github.com/leostera/spock and set SPOCK=/path/to/spock")
    asset, want_sha = asset_info
    url = f"{SPOCK_RELEASE}/{asset}"
    os.makedirs(cache, exist_ok=True)
    archive = os.path.join(cache, asset + ".part")
    print(f"downloading {SPOCK_ENGINE} -> {binary} (once)", file=sys.stderr)
    try:
        with urllib.request.urlopen(url, timeout=30) as resp, open(archive, "wb") as out:
            shutil.copyfileobj(resp, out)
    except (urllib.error.URLError, OSError) as e:
        if os.path.exists(archive):
            os.remove(archive)
        setup_needed(f"cannot download {url} ({e}); offline, or GitHub is blocked.",
                     f"rerun where there is network, or install {SPOCK_ENGINE} and set SPOCK=/path/to/spock")
    got_sha = hashlib.sha256(open(archive, "rb").read()).hexdigest()
    if got_sha != want_sha:
        os.remove(archive)
        sys.exit(f"spock archive checksum mismatch for {asset}: got {got_sha}, want {want_sha}")
    try:
        part = binary + ".part"
        if asset.endswith(".zip"):
            with zipfile.ZipFile(archive) as zf:
                member = next((m for m in zf.namelist() if os.path.basename(m) == exe), None)
                if not member:
                    sys.exit(f"{exe} not found inside {asset}")
                with zf.open(member) as src, open(part, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        else:
            with tarfile.open(archive, "r:gz") as tf:
                member = next((m for m in tf.getmembers() if m.isfile() and os.path.basename(m.name) == exe), None)
                if not member:
                    sys.exit(f"{exe} not found inside {asset}")
                with tf.extractfile(member) as src, open(part, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        os.chmod(part, 0o755)
        os.replace(part, binary)
    finally:
        if os.path.exists(archive):
            os.remove(archive)
    return binary


# ---------- TLA+ values ----------

TOK = re.compile(r'\s*("(?:[^"\\]|\\.)*"|<<|>>|\|->|:>|@@|-?\d+|[A-Za-z_][\w]*|[\[\](){},])')


def parse_value(text):
    toks, pos = [], 0
    while pos < len(text):
        m = TOK.match(text, pos)
        if not m:
            if text[pos:].strip():
                return text.strip()  # a shape this parser does not know; keep the raw text
            break
        toks.append(m.group(1))
        pos = m.end()
    try:
        val, i = _value(toks, 0)
        return val if i == len(toks) else text.strip()
    except (IndexError, ValueError):
        return text.strip()


def _value(t, i):
    x = t[i]
    if x[0] == '"':
        return x[1:-1], i + 1
    if re.fullmatch(r"-?\d+", x):
        return int(x), i + 1
    if x in ("TRUE", "FALSE"):
        return x == "TRUE", i + 1
    if x == "<<":
        items, i = _items(t, i + 1, ">>")
        return tuple(items), i
    if x == "{":
        items, i = _items(t, i + 1, "}")
        return frozenset(items) if all(_hashable(v) for v in items) else tuple(items), i
    if x == "[":  # record [a |-> 1, b |-> 2]
        rec, i = {}, i + 1
        while t[i] != "]":
            k = t[i]
            if t[i + 1] != "|->":
                raise ValueError
            v, i = _value(t, i + 2)
            rec[k] = v
            if t[i] == ",":
                i += 1
        return rec, i + 1
    if x == "(":  # function (k :> v @@ k2 :> v2)
        fn, i = {}, i + 1
        while t[i] != ")":
            k, i = _value(t, i)
            if t[i] != ":>":
                raise ValueError
            v, i = _value(t, i + 1)
            fn[k] = v
            if t[i] == "@@":
                i += 1
        return fn, i + 1
    if re.fullmatch(r"[A-Za-z_]\w*", x):
        return x, i + 1  # model value
    raise ValueError(x)


def _items(t, i, end):
    out = []
    while t[i] != end:
        v, i = _value(t, i)
        out.append(v)
        if t[i] == ",":
            i += 1
    return out, i + 1


def _hashable(v):
    try:
        hash(v)
        return True
    except TypeError:
        return False


def show(v):
    if isinstance(v, str):
        return f'"{v}"'
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, dict):
        return "[" + ", ".join(f"{k} |-> {show(x)}" for k, x in v.items()) + "]"
    if isinstance(v, (tuple, frozenset)):
        o, c = ("<<", ">>") if isinstance(v, tuple) else ("{", "}")
        return o + ", ".join(show(x) for x in (v if isinstance(v, tuple) else sorted(v, key=str))) + c
    return str(v)


def canon(v):
    """show() with function and record keys sorted, so two printings of one value compare equal."""
    if isinstance(v, dict):
        return "[" + ", ".join(f"{k} |-> {canon(v[k])}" for k in sorted(v, key=str)) + "]"
    if isinstance(v, (tuple, frozenset)):
        items = [canon(x) for x in v]
        return ("<<" + ", ".join(items) + ">>") if isinstance(v, tuple) else ("{" + ", ".join(sorted(items)) + "}")
    return show(v)


# ---------- TLC-format output (everystate prints TLC's format) ----------

STATE = re.compile(r"^State (\d+): (.*)$")
BACK = re.compile(r"^(?:State \d+: )?Back to state:? (\d+)(?::\s*(.*))?")
VAR = re.compile(r"^(?:/\\ )?(\w+) = (.*)$")


def parse_trace(out):
    """TLC's error trace: [{'action': name, 'args': str, 'vars': {name: value}}], plus a lasso target."""
    states, cur, var, buf, loop = [], None, None, [], None

    def flush():
        nonlocal var, buf
        if cur is not None and var:
            cur["vars"][var] = parse_value(" ".join(buf))
        var, buf = None, []

    for line in out.splitlines():
        m, b = STATE.match(line), BACK.match(line)
        if b:
            flush()
            loop = int(b.group(1))
            am = re.match(r"<([\w!]+)(\(.*?\))?", b.group(2) or "")
            if 0 < loop <= len(states):  # the step that closes the lasso, back onto state `loop`
                states.append({"action": am.group(1) if am else "back", "args": (am.group(2) or "").strip("()") if am else "",
                               "vars": dict(states[loop - 1]["vars"])})
            cur = None
            continue
        if m:
            flush()
            head = m.group(2).strip()
            if head == "Stuttering" and states:
                loop = len(states)
                cur = None
                continue
            am = re.match(r"<([\w!]+)(\(.*?\))?(?: line .*)?>", head)
            action = "init" if "Initial predicate" in head else am.group(1) if am else head
            cur = {"action": action, "args": (am.group(2) or "").strip("()") if am else "", "vars": {}}
            states.append(cur)
            continue
        if cur is None:
            continue
        vm = VAR.match(line)
        if vm:
            flush()
            var, buf = vm.group(1), [vm.group(2)]
        elif line.strip() and var:
            buf.append(line.strip())
        elif not line.strip():
            flush()
            cur = None
    flush()
    return states, loop


def violated_name(out):
    m = re.search(r"Error: (?:Invariant|Action property|Temporal property) (\S+) (?:is|was) violated", out)
    if m:
        return m.group(1)
    if "Temporal properties were violated" in out:
        return "a temporal property"
    if "Deadlock reached" in out:
        return DEADLOCK
    m = re.search(r"Error: (?:The )?(?:first argument of )?Assert", out)
    return "assert" if m else None


def stats(out):
    g = re.search(r"(\d[\d,]*) states generated, (\d[\d,]*) distinct states found", out)
    d = re.search(r"depth of the complete state graph search is (\d+)", out)
    return (f"{g.group(2)} distinct states" if g else "") + (f", depth {d.group(1)}" if d else "")


def run_es(es, spec, cfg, timeout, extra_lib=None, extra=()):
    """(exit code or None on timeout, output, seconds). Runs in the spec's folder, where its modules are."""
    lib = os.path.dirname(os.path.abspath(spec))
    cmd = [*es_cmd(es, extra_lib), "-config", cfg, *extra, os.path.basename(spec)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=lib, timeout=timeout)
        code, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        code, out = None, (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    return code, out, time.time() - t0


def tail(out, n=25):
    return "\n".join(out.strip().splitlines()[-n:])


# ---------- config ----------

def read_cfg(path):
    text = re.sub(r"\\\*.*", "", open(path).read())
    text = re.sub(r"\(\*.*?\*\)", "", text, flags=re.S)
    parts = re.split(r"\b(" + "|".join(CFG_KEYS) + r")\b", text)
    return [(parts[i], parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


def cfg_rules(sections):
    invs, props, deadlock = [], [], True
    for k, v in sections:
        if k in ("INVARIANT", "INVARIANTS"):
            invs += v.split()
        elif k in ("PROPERTY", "PROPERTIES"):
            props += v.split()
        elif k == "CHECK_DEADLOCK":
            deadlock = v.split()[0] != "FALSE"
    return invs, props, deadlock


def write_cfg(sections, folder, name, invs=(), props=(), deadlock=False, extra=()):
    lines = [f"{k} {v}" for k, v in sections if k not in RULE_KEYS]
    if invs:
        lines.append("INVARIANT " + " ".join(invs))
    if props:
        lines.append("PROPERTY " + " ".join(props))
    lines.append(f"CHECK_DEADLOCK {'TRUE' if deadlock else 'FALSE'}")
    path = os.path.join(folder, name + ".cfg")
    with open(path, "w") as f:
        f.write("\n".join(lines + list(extra)) + "\n")
    return path


# ---------- every rule ----------

def check_rules(es, spec, cfg, a):
    """Each rule -> {'outcome': holds | broken | not checked, ...}. A broken rule is dropped and the check reruns, so
    every rule gets a verdict. Invariants and deadlock share runs; each PROPERTY gets its own run."""
    sections = read_cfg(cfg)
    invs, props, dl = cfg_rules(sections)
    tmp = tempfile.mkdtemp(prefix="tla-rules-")
    verdicts, runs, space, stop = {}, 0, None, None
    pending, check_dl = list(invs), dl
    batches = [("safety", None)] + [("property", p) for p in props]
    for kind, prop in batches:
        while True:
            names = ([*pending] + ([DEADLOCK] if check_dl else [])) if kind == "safety" else [prop]
            if not names or stop:
                break
            runs += 1
            c = write_cfg(sections, tmp, f"run{runs}", pending if kind == "safety" else (),
                          [prop] if prop else (), check_dl if kind == "safety" else False)
            code, out, secs = run_es(es, spec, c, a.timeout)
            if code is None:
                for n in names:
                    verdicts[n] = {"outcome": "not checked", "why": f"no result in {a.timeout}s (--timeout)"}
                break
            if code == 0:
                space = space or stats(out)
                for n in names:
                    verdicts[n] = {"outcome": "holds", "secs": secs}
                break
            # Each progress run selects exactly one property, even if the diagnostic omits its name.
            name = prop if code == 13 else violated_name(out)
            if code in (11, 12, 13) and name in names:
                states, loop = parse_trace(out)
                verdicts[name] = {"outcome": "broken", "states": states, "loop": loop,
                                  "steps": walk(states, a.chart), "secs": secs}
                if kind == "property":
                    break
                if name == DEADLOCK:
                    check_dl = False
                else:
                    pending.remove(name)
                continue
            stop = f"{EXIT.get(code, f'exit {code}')}:\n{tail(out)}"
            for n in names:
                verdicts[n] = {"outcome": "not checked", "why": EXIT.get(code, f"exit {code}")}
            break
    for n in [*invs, *([DEADLOCK] if dl else []), *props]:
        verdicts.setdefault(n, {"outcome": "not checked", "why": "an earlier run stopped"})
    shutil.rmtree(tmp, ignore_errors=True)
    return {"rules": verdicts, "order": [*invs, *([DEADLOCK] if dl else []), *props], "space": space, "stop": stop}


def report_rules(label, cfg, res):
    v = res["rules"]
    broken = [n for n in res["order"] if v[n]["outcome"] == "broken"]
    unchecked = [n for n in res["order"] if v[n]["outcome"] == "not checked"]
    head = "every rule holds" if not broken and not unchecked else \
        ", ".join(x for x in (f"{len(broken)} broken" if broken else "", f"{len(unchecked)} not checked" if unchecked else "") if x)
    print(f"{label} ({os.path.basename(cfg)}): {head} · {res['space'] or 'state space not completed'} · "
          f"{ENGINE}")
    for n in res["order"]:
        r = v[n]
        if r["outcome"] == "broken":
            print(f"  {n}: broken, {len(r['steps'])} steps")
            print_steps(r["steps"], r["loop"], indent="    ")
        elif r["outcome"] == "not checked":
            print(f"  {n}: not checked ({r['why']})")
        else:
            print(f"  {n}: holds")
    if res["stop"]:
        print(res["stop"])


def final_code(res):
    outs = [r["outcome"] for r in res["rules"].values()]
    return 1 if "broken" in outs else 2 if "not checked" in outs or res["stop"] else 0


# ---------- chart paths ----------

def chart_var(names, chart):
    names = list(names)
    exact = [v for v in names if v == chart]
    return (exact or [v for v in names if v.endswith("_" + chart)] or [None])[0]


def positions(vars_, cv):
    v = vars_.get(cv)
    if isinstance(v, dict):
        return {str(k): str(x) for k, x in v.items()}
    return {"user": str(v)} if v is not None else {}


def walk(states, chart):
    """Per step: who moved, what it did, which node it left and reached, and what else changed."""
    cv = chart_var(states[0]["vars"] if states else [], chart)
    prefix = cv[: -len(chart)] if cv and cv != chart else ""
    steps, prev = [], None
    for s in states:
        pos = positions(s["vars"], cv)
        if prev is None:
            prev = s
            continue
        ppos = positions(prev["vars"], cv)
        movers = [a for a in pos if pos.get(a) != ppos.get(a)]
        actor = (movers[0] if movers else s["args"].strip('"') or "-")
        changed = []
        for k, v in s["vars"].items():
            if k == cv or prev["vars"].get(k) == v:
                continue
            old = prev["vars"].get(k)
            if isinstance(v, dict) and isinstance(old, dict):
                changed += [f"{k[len(prefix):]}[{i}] = {show(x)}" for i, x in v.items() if old.get(i) != x]
            else:
                changed.append(f"{k[len(prefix):]} = {show(v)}")
        steps.append({"actor": actor, "action": s["action"][len(prefix):] if s["action"].startswith(prefix) else s["action"],
                      "src": ppos.get(actor), "dst": pos.get(actor), "changed": changed})
        prev = s
    return steps


def actor_path(states, chart, actor):
    cv = chart_var(states[0]["vars"] if states else [], chart)
    seq = []
    for s in states:
        n = positions(s["vars"], cv).get(actor)
        if n and (not seq or seq[-1] != n):
            seq.append(n)
    return seq


def print_steps(steps, loop=None, indent="  "):
    for i, s in enumerate(steps, 1):
        move = f"{s['src']} -> {s['dst']}" if s["src"] != s["dst"] else f"stays on {s['dst']}"
        extra = f"   ({'; '.join(s['changed'])})" if s["changed"] else ""
        print(f"{indent}{i}. {s['actor']} {s['action']}: {move}{extra}")
    if loop == len(steps) + 1:
        print(f"{indent}... the final state repeats forever (stuttering)")
    elif loop:
        print(f"{indent}... and from there the last {len(steps) - loop + 1} steps repeat forever")


# ---------- the chart (.viz) ----------

ID = r"[\w.$-]+"
PATH = re.compile(rf"^([+\-~!*?]?)(?:({ID}):\s+)?({ID}(?:\s*>\s*{ID})*)\s*(?:(=>|=\|)\s*({ID}))?\s*(\|.*)?$")
EDGE = re.compile(rf"^({ID}(?:\s*,\s*{ID})*|\[\*\])\s*(?:->|~>)\s*({ID}(?:\s*,\s*{ID})*)\s*(?::.*)?$")


def read_chart(path):
    """Nodes with their `state:` predicate and `fails:` invariant, the drawn arrows, and the named story paths."""
    lines = open(path).read().splitlines()
    nodes, stories, edges, starts, cur = {}, [], set(), set(), None
    for i, raw in enumerate(lines):
        t = raw.strip()
        d = re.match(r"^\s+(state|fails):\s*(.*)$", raw)
        if d and cur:
            nodes[cur][d.group(1)] = d.group(2).strip()
            continue
        if not t or t.startswith(("//", "==", "view:", "ranks:", "title ", "sub ", "base ", "tone ", "group ", "theme ",
                                  "meter:")) or re.match(r"^\s", raw):
            continue
        cur = None
        e = EDGE.match(t)
        if e:
            dsts = re.split(r"\s*,\s*", e.group(2))
            if e.group(1) == "[*]":
                starts.update(dsts)
            else:
                edges.update((s, x) for s in re.split(r"\s*,\s*", e.group(1)) for x in dsts)
            continue
        p = PATH.match(t)
        if p and (p.group(4) or p.group(6) or ">" in p.group(3)):
            ids = re.split(r"\s*>\s*", p.group(3)) + ([p.group(5)] if p.group(5) else [])
            edges.update((x, y) for x, y in zip(ids, ids[1:]) if x != y)
            if p.group(2) and p.group(4):
                stories.append({"name": p.group(2), "ids": ids, "line": i})
            continue
        n = re.match(rf"^([+\-~!*?]?)({ID}):\s*(.*)$", t)
        if n:
            cur = n.group(2)
            nodes[cur] = {"line": i, "state": None, "fails": None}
    return lines, nodes, stories, edges, starts


def mark_node(lines, nodes, nid, mark):
    i = nodes[nid]["line"]
    lines[i] = re.sub(r"^(\s*)[+\-~!*?]?", lambda m: m.group(1) + mark, lines[i], count=1)


# ---------- the state graph ----------

def unescape_dot(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            out.append("\n" if s[i + 1] == "n" else s[i + 1])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def label_vars(label):
    vars_, var, buf = {}, None, []
    for line in label.split("\n"):
        vm = VAR.match(line)
        if vm:
            if var:
                vars_[var] = parse_value(" ".join(buf))
            var, buf = vm.group(1), [vm.group(2)]
        elif var and line.strip():
            buf.append(line.strip())
    if var:
        vars_[var] = parse_value(" ".join(buf))
    return vars_


def read_dot(path):
    nodes, init, edges = {}, [], []
    node = re.compile(r'^(-?\d+) \[label="((?:[^"\\]|\\.)*)"(.*)\]')
    edge = re.compile(r'^(-?\d+) -> (-?\d+)(?: \[label="((?:[^"\\]|\\.)*)")?')
    for line in open(path):
        m = edge.match(line)
        if m:
            edges.append((m.group(1), m.group(2), unescape_dot(m.group(3) or "")))
            continue
        m = node.match(line)
        if m:
            nodes[m.group(1)] = label_vars(unescape_dot(m.group(2)))
            if "filled" in m.group(3):
                init.append(m.group(1))
    return nodes, init, edges


class Graph:
    def __init__(self, nodes, init, edges, marks, cv):
        self.nodes, self.init, self.edges, self.marks, self.cv = nodes, init, edges, marks, cv
        self.succ = collections.defaultdict(list)
        for s, t, act in edges:
            if s != t:
                self.succ[s].append((t, act))
        self.pos = {fp: positions(v, cv) for fp, v in nodes.items()}

    def hops(self):
        """(from node, to node) -> actions: each step of the model, seen as one actor moving on the chart."""
        out = collections.defaultdict(set)
        for s, t, act in self.edges:
            for actor, n in self.pos[t].items():
                if self.pos[s].get(actor) != n:
                    out[(self.pos[s].get(actor), n)].add(act or "?")
        return out

    def trace(self, path):
        """A BFS path of (fp, action) as parse_trace-shaped states, so walk() can narrate it."""
        return [{"action": act or "init", "args": "", "vars": self.nodes[fp]} for fp, act in path]

    def bfs(self, starts, step, goal):
        """Shortest path over (state, tag) pairs. starts: [(fp, tag)]; step(fp, tag, t) -> tag; goal(fp, tag)."""
        prev, q = {}, collections.deque()
        for st in starts:
            if st not in prev:
                prev[st] = None
                q.append(st)
        while q:
            cur = q.popleft()
            if goal(*cur):
                path, x = [], cur
                while x is not None:
                    back = prev[x]
                    path.append((x[0], back[1] if back else None))
                    x = back[0] if back else None
                return path[::-1]
            for t, act in self.succ[cur[0]]:
                nxt = (t, step(cur[0], cur[1], t))
                if nxt not in prev:
                    prev[nxt] = (cur, act)
                    q.append(nxt)
        return None


def state_graph(es, spec, cfg, a, preds):
    """The full state graph for cfg, with the states where each `state:` predicate holds; or (None, why)."""
    sections = read_cfg(cfg)
    tmp = tempfile.mkdtemp(prefix="tla-graph-")
    try:
        c = write_cfg(sections, tmp, "graph")
        code, out, _ = run_es(es, spec, c, a.timeout, extra=["-dump", "dot,actionlabels", os.path.join(tmp, "graph")])
        dot = os.path.join(tmp, "graph.dot")
        if code != 0 or not os.path.exists(dot):
            return None, "no result in time" if code is None else f"{EXIT.get(code, code)}: {tail(out, 5)}"
        nodes, init, edges = read_dot(dot)
        if len(nodes) > a.graph_limit:
            return None, f"{len(nodes)} states, over --graph-limit {a.graph_limit}"
        names = list(next(iter(nodes.values())).keys()) if nodes else []
        cv = chart_var(names, a.chart)
        marks = {nid: set() for nid in preds}
        if preds and nodes:
            marks = mark_states(es, spec, sections, tmp, a, preds, names, nodes)
        return Graph(nodes, init, edges, marks, cv), None
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def mark_states(es, spec, sections, tmp, a, preds, names, nodes):
    """Run once with an invariant that prints each state where a chart predicate holds."""
    name = os.path.splitext(os.path.basename(spec))[0]
    tag = "chartmark" + hashlib.sha1(spec.encode()).hexdigest()[:8]
    mod = f"ChartMark_{name}"
    vals = ", ".join(names)
    body = "\n".join(f'  /\\ (({p}) => PrintT(<<"{tag}", "{nid}", {vals}>>))' for nid, p in preds.items())
    with open(os.path.join(tmp, mod + ".tla"), "w") as f:
        f.write(f"---- MODULE {mod} ----\nEXTENDS {name}, TLC\nChartMark ==\n{body}\n====\n")
    c = write_cfg(sections, tmp, mod, invs=["ChartMark"])
    lib = os.path.dirname(os.path.abspath(spec))
    code, out, _ = run_es(es, os.path.join(tmp, mod + ".tla"), c, a.timeout, extra_lib=lib)
    if code != 0:
        sys.exit(f"chart predicates failed to evaluate ({EXIT.get(code, code)}):\n{tail(out)}")
    by_value = {tuple(canon(v.get(n)) for n in names): fp for fp, v in nodes.items()}
    marks, buf = {nid: set() for nid in preds}, []
    for line in out.splitlines():
        if not buf and not (line.lstrip().startswith("<<") and tag in line):
            continue
        buf.append(line)
        v = parse_value(" ".join(buf))
        if isinstance(v, tuple) and len(v) == len(names) + 2 and v[0] == tag:
            fp = by_value.get(tuple(canon(x) for x in v[2:]))
            if fp:
                marks[v[1]].add(fp)
            buf = []
        elif len(buf) > 500:
            buf = []
    return marks


def story_path(g, ids, end_pred):
    """Shortest behavior in which one actor walks the drawn ids in order (consecutive chart nodes), ending on
    the last id, or for an outcome node (end_pred), with its predicate holding once the actor walked the rest."""
    want = ids[:-1] if end_pred else ids
    k = len(want)

    def adv(p, v):  # longest prefix of `want` that ends the walk so far
        seq = want[:p] + [v]
        for n in range(min(len(seq), k), 0, -1):
            if seq[-n:] == want[:n]:
                return n
        return 0

    best = None
    actors = sorted({x for fp in g.init for x in g.pos[fp]})
    for actor in actors:
        def step(s, p, t, actor=actor):
            v, before = g.pos[t].get(actor), g.pos[s].get(actor)
            if p == k and end_pred:
                return p
            return p if v == before else adv(p, v)

        def goal(s, p):
            return p == k and (not end_pred or s in end_pred)

        path = g.bfs([(fp, adv(0, g.pos[fp].get(actor))) for fp in g.init], step, goal)
        if path and (best is None or len(path) < len(best[1])):
            best = (actor, path)
    return best


def any_path(g, end, end_pred):
    """Shortest behavior reaching the end node by any route: (actor, path)."""
    goal = (lambda s, _: s in end_pred) if end_pred else (lambda s, _: end in g.pos[s].values())
    path = g.bfs([(fp, 0) for fp in g.init], lambda s, p, t: 0, goal)
    if not path:
        return None
    last = path[-1][0]
    actor = next((x for x, n in g.pos[last].items() if n == end), None)
    if actor is None:
        steps = walk(g.trace(path), g.cv)
        actor = steps[-1]["actor"] if steps else next(iter(g.pos[last]), "user")
    return actor, path


def judge_stories(g, nodes, stories):
    """story name -> (verdict: works | other route | unreached, actor path the model took or None)"""
    res = {}
    for st in stories:
        end = st["ids"][-1]
        if end not in nodes or nodes[end]["fails"]:
            continue
        pred = g.marks.get(end) if nodes[end]["state"] else None
        hit = story_path(g, st["ids"], pred)
        if hit:
            res[st["name"]] = ("works", actor_path(g.trace(hit[1]), g.cv, hit[0]))
            continue
        alt = any_path(g, end, pred)
        res[st["name"]] = ("other route", actor_path(g.trace(alt[1]), g.cv, alt[0])) if alt else ("unreached", None)
    return res


# ---------- witness fallback, for a graph over --graph-limit ----------

def witness(es, spec, cfg, pred, a):
    """Find a behavior reaching a state where pred holds, by checking ~pred as an invariant."""
    name = os.path.splitext(os.path.basename(spec))[0]
    tmp = tempfile.mkdtemp(prefix="tla-witness-")
    mod = f"Witness_{name}"
    with open(os.path.join(tmp, mod + ".tla"), "w") as f:
        f.write(f"---- MODULE {mod} ----\nEXTENDS {name}\nWitnessNotReached == ~({pred})\n====\n")
    c = write_cfg(read_cfg(cfg), tmp, mod, invs=["WitnessNotReached"])
    lib = os.path.dirname(os.path.abspath(spec))
    code, out, _ = run_es(es, os.path.join(tmp, mod + ".tla"), c, a.timeout, extra_lib=lib)
    shutil.rmtree(tmp, ignore_errors=True)
    if code == 12:
        return parse_trace(out)[0]
    if code == 0:
        return None
    sys.exit(f"witness check failed ({EXIT.get(code, code)}) for: {pred}\n{tail(out)}")


def witness_stories(es, spec, cfg, nodes, stories, a):
    res = {}
    for st in stories:
        end = st["ids"][-1]
        if end not in nodes or nodes[end]["fails"]:
            continue
        pred = nodes[end]["state"] or f'\\E x \\in DOMAIN {a.chart} : {a.chart}[x] = "{end}"'
        tr = witness(es, spec, cfg, pred, a)
        if tr is None:
            res[st["name"]] = ("unreached", None)
            continue
        steps = walk(tr, a.chart)
        path = actor_path(tr, a.chart, steps[-1]["actor"] if steps else "user")
        drawn = st["ids"][:-1] if nodes[end]["state"] else st["ids"]
        along = any(path[i:i + len(drawn)] == drawn for i in range(len(path)))
        res[st["name"]] = ("works" if along else "other route", path)  # only the shortest witness is checked
    return res


# ---------- commands ----------

def coverage_gap(cfg, rules, required):
    invs, props, _ = rules
    configured = set(invs + props)
    missing = sorted(set(required) - configured)
    if missing:
        return f"{cfg}: not checked (missing configured rules: {', '.join(missing)})"
    if not configured:
        return f"{cfg}: not checked (no named INVARIANT or PROPERTY)"
    return None


def cmd_run(a):
    spec = os.path.abspath(a.spec)
    cfg = os.path.abspath(a.config or os.path.splitext(spec)[0] + ".cfg")
    baseline = cfg_rules(read_cfg(cfg))
    gap = coverage_gap(cfg, baseline, a.require_rule)
    if not gap and a.fix:
        invs, props, baseline_dl = baseline
        fixed = cfg_rules(read_cfg(a.fix))
        gap = coverage_gap(a.fix, fixed, invs + props)
        if not gap and baseline_dl and not fixed[2]:
            gap = f"{a.fix}: not checked (baseline deadlock check disabled)"
    if gap:
        print(gap, file=sys.stderr)
        return 2
    es = engine_path()
    now = check_rules(es, spec, cfg, a)
    report_rules("current", cfg, now)
    after = None
    if a.fix:
        fcfg = os.path.abspath(a.fix)
        after = check_rules(es, spec, fcfg, a)
        report_rules("fixed", fcfg, after)
    if a.viz:
        write_chart(a, es, spec, cfg, now, after)
    if after and (now["stop"] or any(r["outcome"] == "not checked" for r in now["rules"].values())):
        return 2
    return final_code(after or now)


def compare(a, es, spec, cfg, nodes, stories, edges, starts):
    """Stories and the chart-versus-model diff for one config."""
    preds = {nid: n["state"] for nid, n in nodes.items() if n["state"]}
    g, why = state_graph(es, spec, cfg, a, preds)
    if g is None:
        print(f"  ({os.path.basename(cfg)}: state graph skipped, {why}; stories by witness, no arrow check)")
        return witness_stories(es, spec, cfg, nodes, stories, a), None
    return judge_stories(g, nodes, stories), g


def write_chart(a, es, spec, cfg, now, after):
    lines, nodes, stories, edges, starts = read_chart(a.viz)
    print("stories:")
    r_now, g_now = compare(a, es, spec, cfg, nodes, stories, edges, starts)
    r_fix, g_fix = compare(a, es, spec, os.path.abspath(a.fix), nodes, stories, edges, starts) if a.fix else (r_now, g_now)
    add = []
    for st in stories:
        if st["name"] not in r_now:
            continue
        (v0, p0), (v1, p1) = r_now[st["name"]], r_fix[st["name"]]
        end = st["ids"][-1]
        if v0 == "works" and v1 == "works":
            verdict = "works"
        elif v1 == "works":
            verdict = "fixed"
            lines[st["line"]] = "+" + lines[st["line"]].lstrip("+-!?")
            mark_node(lines, nodes, end, "+")
        else:
            if v0 == "works":
                verdict = "broken by the fix"
            else:
                verdict = "unreached" if v1 == "unreached" else f"reached only via {' > '.join(p1 or p0)}, not the drawn path"
            mark_node(lines, nodes, end, "?")
            lines[st["line"]] = re.sub(r"=>(\s*[\w.$-]+)", r"=|\1", lines[st["line"]], count=1)  # stopped before its end
        print(f"  {st['name']}: {verdict}")

    # The chart is the intent and the model is the code: any difference between them is a finding.
    positions_ = {nid for nid, n in nodes.items() if not n["state"] and not n["fails"]}
    graphs = [(lbl, g) for lbl, g in (("current", g_now), ("fixed", g_fix if a.fix else None)) if g]
    seen_undrawn = set()
    for lbl, g in graphs:
        hops = g.hops()
        undrawn = {h: acts for h, acts in hops.items() if h not in edges and h not in seen_undrawn}
        off_chart = sorted({n for p in g.pos.values() for n in p.values()} - set(nodes))
        start_now = {n for fp in g.init for n in g.pos[fp].values()}
        if undrawn or off_chart or (starts and start_now - starts):
            print(f"model ({lbl}) does what the chart does not draw:")
        for n in off_chart:
            print(f"  {a.chart} = \"{n}\" is not a node on the chart")
        for n in sorted(start_now - starts) if starts else []:
            print(f"  starts on {n}, the chart starts on {', '.join(sorted(starts))}")
        for (s, t), acts in sorted(undrawn.items(), key=str):
            seen_undrawn.add((s, t))
            print(f"  {s} -> {t} by {', '.join(sorted(acts))}: no arrow on the chart")
            name = "undrawn_" + re.sub(r"\W", "_", f"{s}_{t}")
            add.append(f"!{name}: {s} > {t} | {', '.join(sorted(acts))} | The {lbl} model takes this step and "
                       f"the chart has no arrow for it: draw it, or find why the code allows it.")
    if graphs:
        taken = set().union(*(g.hops().keys() for _, g in graphs))
        reached = set().union(*({n for p in g.pos.values() for n in p.values()} for _, g in graphs))
        dead = sorted(e for e in edges if e[0] in positions_ and e[1] in positions_ and e[0] != e[1] and e not in taken)
        never = sorted(positions_ - reached)
        if dead or never:
            print("chart draws what the model never does:")
        for s, t in dead:
            print(f"  {s} -> {t}: the model never takes this arrow")
        for n in never:
            print(f"  {n}: the model never reaches this node")

    final = after or now
    for nid, n in nodes.items():
        if n["fails"] and n["fails"] not in final["order"] and n["fails"] not in now["order"]:
            print(f"  {nid}: fails: {n['fails']} names no rule in the config")
    for label, res in (("current", now), ("fixed", after)):
        if not res:
            continue
        for rule in res["order"]:
            r = res["rules"][rule]
            if r["outcome"] != "broken":
                continue
            harm = next((nid for nid, n in nodes.items() if n["fails"] == rule), None)
            if harm:
                mark_node(lines, nodes, harm, "!")
            else:
                harm = "violated_" + re.sub(r"\W", "_", rule)
                add.append(f"!{harm}: Stuck: no step out [state]" if rule == DEADLOCK else f"!{harm}: {rule} fails [state]")
            last = r["steps"][-1]["actor"] if r["steps"] else "user"
            path = actor_path(r["states"], a.chart, last) or [harm]
            for s in r["steps"]:
                hop = f"{s['src']} > {s['dst']}" if s["src"] and s["dst"] and s["src"] != s["dst"] else (s["dst"] or harm)
                note = f"{s['action']}" + (f": {'; '.join(s['changed'])}" if s["changed"] else "")
                add.append(f"!{hop} | {s['actor']} | {note}")
            story = ", then ".join(f"{s['actor']} {s['action']}" for s in r["steps"])
            loop = " The last steps repeat forever." if r["loop"] else ""
            if r["loop"] == len(r["states"]):
                loop = " The final state repeats forever."
            cx = ("cx_fixed_" if label == "fixed" else "cx_") + re.sub(r"\W", "_", rule)
            chain = " > ".join(path) if path != [harm] else path[0]
            add.append(f"!{cx}: {chain} => {harm} | {label} counterexample | {story}: {rule} fails.{loop}")
    for nid, n in nodes.items():
        if n["fails"] and final["rules"].get(n["fails"], {}).get("outcome") == "holds" \
                and now["rules"].get(n["fails"], {}).get("outcome") != "broken":
            print(f"  {nid}: never reached ({n['fails']} holds)")
    out = a.o or os.path.splitext(a.viz)[0] + ".checked.viz"
    with open(out, "w") as f:
        f.write("\n".join(lines + add) + "\n")
    print(f"chart: {out}")
    if os.path.exists(VIZ_PY):
        subprocess.run([sys.executable, VIZ_PY, "check", out])


def cmd_log(a):
    out = sys.stdin.read() if a.trace == "-" else open(a.trace).read()
    states, loop = parse_trace(out)
    if not states:
        print("no trace in the log")
        return 0
    steps = walk(states, a.chart)
    print(f"counterexample for {violated_name(out) or '?'}, {len(steps)} steps:")
    print_steps(steps, loop)
    return 1


def cmd_conform(a, rest):
    """everystate conform with the pinned engine; its exit code is the result."""
    spec = os.path.abspath(a.spec)
    cfg = os.path.abspath(a.config or os.path.splitext(spec)[0] + ".cfg")
    cmd = [engine_path(), "conform", "-trace", os.path.abspath(a.trace), "-config", cfg, *rest, os.path.basename(spec)]
    return subprocess.run(cmd, cwd=os.path.dirname(spec)).returncode


# ---------- spock + everystate bridge & unified pipeline ----------

def parse_action_map(items):
    """Parse ['State::press=Press', ...] into a dict."""
    out = {}
    for item in items or ():
        if "=" not in item:
            sys.exit(f"invalid --action-map {item!r}: expected SPOCK_ACTION=TLA_ACTION")
        k, v = item.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def parse_fields(items):
    """Parse ['credits', 'card,credits'] into a deduplicated list of field names (or None if empty)."""
    out = []
    for item in items or ():
        for part in item.split(","):
            part = part.strip()
            if part and part not in out:
                out.append(part)
    return out or None


def default_tla_action(spock_action):
    """Map Spock action ('State::press' or 'place_order') to TLA+ PascalCase ('Press', 'PlaceOrder')."""
    short = spock_action.split("::")[-1]
    if "_" not in short and short[:1].isupper():
        return short
    return "".join(p[:1].upper() + p[1:] for p in short.split("_") if p)


def spock_trace_to_everystate(entries, action_map=None, fields=None):
    """Convert Spock trace entries (check --json .trace or Spock JSONL) to EveryState conform JSONL records."""
    amap = action_map or {}
    out = []
    for entry in entries:
        st = entry.get("state") or {}
        if fields is not None:
            obs = {k: st[k] for k in fields if k in st}
        else:
            obs = {k: v for k, v in st.items() if isinstance(v, (int, bool))}
        act = entry.get("action")
        if act is None:
            out.append({"state": obs})
        else:
            short = act.split("::")[-1]
            tla_act = amap.get(act) or amap.get(short) or default_tla_action(act)
            rec = {"action": tla_act}
            args = entry.get("args")
            if args is None and "params" in entry:
                args = entry.get("params")
            if args:
                rec["params"] = list(args)
            if obs:
                rec["state"] = obs
            out.append(rec)
    return out


def write_jsonl(records, path):
    with open(path, "w") as f:
        for rec in records:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def run_spock_json(spock_bin, args, cwd, timeout):
    """Run spock with --json; return (exit_code_or_None, parsed_dict_or_None, combined_output, seconds)."""
    cmd = [spock_bin, *args, "--json"]
    if args[0] in ("check", "prove"):
        cmd.append("--ignore-expect")  # A known violation must still fail as a proposed fix.
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, timeout=timeout)
        secs = time.time() - t0
        data = None
        if p.stdout.strip():
            try:
                data = json.loads(p.stdout)
            except json.JSONDecodeError:
                data = None
        if args[0] in ("check", "prove") and data:
            if data.get("unchecked"):
                return p.returncode, None, "unchecked: " + ", ".join(data["unchecked"]), secs
            if data.get("outcome", {}).get("kind") == "proved" and not data.get("obligations"):
                return p.returncode, None, "empty proof scope", secs
        return p.returncode, data, p.stdout + p.stderr, secs
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return None, None, out, time.time() - t0


def run_es_conform(es, trace_path, spec, cfg, timeout):
    """Run everystate conform quietly; return (exit_code_or_None, combined_output, seconds)."""
    cmd = [es, "conform", "-trace", os.path.abspath(trace_path), "-config", os.path.abspath(cfg), os.path.basename(spec)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(spec)), timeout=timeout)
        return p.returncode, p.stdout + p.stderr, time.time() - t0
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return None, out, time.time() - t0


def bridge_replay(es, trace_entries, tla_spec, cfg, fix_cfg, action_map, fields, timeout, out_path=None):
    """Convert Spock trace entries to EveryState JSONL and replay against baseline (and optional fixed) TLA+ cfg.
    Returns (ok, summary_lines, exit_code)."""
    records = spock_trace_to_everystate(trace_entries, action_map=action_map, fields=fields)
    tmp = None
    try:
        if out_path:
            trace_file = os.path.abspath(out_path)
        else:
            tmp = tempfile.mkdtemp(prefix="spock-bridge-")
            trace_file = os.path.join(tmp, "spock-to-everystate.jsonl")
        write_jsonl(records, trace_file)
        lines = []
        if out_path:
            lines.append(f"  trace: {trace_file} ({len(records)} lines)")
        ok = True
        code_base, out_base, secs_base = run_es_conform(es, trace_file, tla_spec, cfg, timeout)
        if code_base == 12:
            lines.append(f"  baseline ({os.path.basename(cfg)}): reproduces violation (exit 12, {secs_base:.3f}s)")
        elif code_base == 0:
            ok = False
            lines.append(f"  baseline ({os.path.basename(cfg)}): admitted without violation (exit 0) — expected exit 12")
        elif code_base == 20:
            ok = False
            lines.append(f"  baseline ({os.path.basename(cfg)}): rejected trace (exit 20) — check --action-map / --fields\n{tail(out_base, 6)}")
        else:
            ok = False
            lines.append(f"  baseline ({os.path.basename(cfg)}): error (exit {code_base})\n{tail(out_base, 6)}")
            return False, lines, 2
        if fix_cfg:
            code_fix, out_fix, secs_fix = run_es_conform(es, trace_file, tla_spec, fix_cfg, timeout)
            if code_fix == 20:
                lines.append(f"  fixed ({os.path.basename(fix_cfg)}): rejects counterexample (exit 20, {secs_fix:.3f}s)")
            elif code_fix in (0, 12):
                ok = False
                lines.append(f"  fixed ({os.path.basename(fix_cfg)}): still admits counterexample (exit {code_fix}) — expected exit 20")
            else:
                ok = False
                lines.append(f"  fixed ({os.path.basename(fix_cfg)}): error (exit {code_fix})\n{tail(out_fix, 6)}")
                return False, lines, 2
        return ok, lines, 0 if ok else 1
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


def cmd_bridge(a):
    """Export a Spock counterexample and replay it through EveryState conform."""
    spock_spec = os.path.abspath(a.spock_spec)
    tla_spec = os.path.abspath(a.tla_spec)
    cfg = os.path.abspath(a.config or os.path.splitext(tla_spec)[0] + ".cfg")
    fix_cfg = os.path.abspath(a.fix) if a.fix else None
    amap = parse_action_map(a.action_map)
    fields = parse_fields(a.fields)
    sp = spock_path()
    es = engine_path()
    sp_args = ["check", os.path.basename(spock_spec), "--no-cache"]
    if a.model:
        sp_args += ["--model", a.model]
    code, data, raw, secs = run_spock_json(sp, sp_args, os.path.dirname(spock_spec), a.timeout)
    if code is None or data is None:
        print(f"spock check failed (exit {code}):\n{tail(raw)}", file=sys.stderr)
        return 2
    trace = data.get("trace") or []
    outcome = (data.get("outcome") or {}).get("kind", "?")
    name = (data.get("outcome") or {}).get("name")
    print(f"bridge ({os.path.basename(spock_spec)} [{a.model or 'default'}] -> {os.path.basename(tla_spec)}): "
          f"spock {outcome}{f' ({name})' if name else ''}, {len(trace)} states ({secs:.3f}s)")
    if not trace:
        print("  no counterexample trace to replay")
        return 0 if code == 0 else 1
    ok, lines, rc = bridge_replay(es, trace, tla_spec, cfg, fix_cfg, amap, fields, a.timeout, out_path=a.o)
    for line in lines:
        print(line)
    return rc


def cmd_pipeline(a):
    """Run Spock (check + optional prove), bridge counterexample into EveryState, run EveryState + viz, and check traces."""
    tla_spec = os.path.abspath(a.spec)
    spock_spec = os.path.abspath(a.spock)
    cfg = os.path.abspath(a.config or os.path.splitext(tla_spec)[0] + ".cfg")
    fix_cfg = os.path.abspath(a.fix) if a.fix else None
    amap = parse_action_map(a.action_map)
    fields = parse_fields(a.fields)
    req_actions = parse_fields(a.require_actions)
    req_fields = parse_fields(a.require_fields)

    # Pre-flight TLA+ rule coverage check before invoking engines.
    baseline = cfg_rules(read_cfg(cfg))
    gap = coverage_gap(cfg, baseline, a.require_rule)
    if not gap and fix_cfg:
        invs, props, baseline_dl = baseline
        fixed = cfg_rules(read_cfg(fix_cfg))
        gap = coverage_gap(fix_cfg, fixed, invs + props)
        if not gap and baseline_dl and not fixed[2]:
            gap = f"{fix_cfg}: not checked (baseline deadlock check disabled)"
    if gap:
        print(gap, file=sys.stderr)
        return 2

    sp = spock_path()
    es = engine_path()
    spock_dir = os.path.dirname(spock_spec)
    spock_file = os.path.basename(spock_spec)
    stages = []  # list of (name, passed, error)

    # Stage 1: Spock model check (current / buggy, plus optional fixed)
    print(f"== 1. Spock check ({SPOCK_ENGINE}) ==")
    sp_model = a.spock_model
    sp_args = ["check", spock_file, "--no-cache"] + (["--model", sp_model] if sp_model else [])
    code_cur, data_cur, raw_cur, secs_cur = run_spock_json(sp, sp_args, spock_dir, a.timeout)
    if code_cur is None or data_cur is None:
        print(f"  current ({sp_model or 'default'}): error (exit {code_cur})\n{tail(raw_cur)}")
        return 2
    out_cur = data_cur.get("outcome") or {}
    kind_cur = out_cur.get("kind", "?")
    name_cur = out_cur.get("name")
    trace_cur = data_cur.get("trace") or []
    print(f"  current ({sp_model or 'default'}): {kind_cur}{f' ({name_cur})' if name_cur else ''} · "
          f"{data_cur.get('distinct', '?')} distinct states, depth {data_cur.get('depth', '?')} ({secs_cur:.3f}s)")
    spock_ok = True
    if a.spock_fix:
        fx_args = ["check", spock_file, "--no-cache", "--model", a.spock_fix]
        code_fx, data_fx, raw_fx, secs_fx = run_spock_json(sp, fx_args, spock_dir, a.timeout)
        if code_fx is None or data_fx is None:
            print(f"  fixed ({a.spock_fix}): error (exit {code_fx})\n{tail(raw_fx)}")
            return 2
        out_fx = data_fx.get("outcome") or {}
        kind_fx = out_fx.get("kind", "?")
        print(f"  fixed ({a.spock_fix}): {kind_fx} · "
              f"{data_fx.get('distinct', '?')} distinct states, depth {data_fx.get('depth', '?')} ({secs_fx:.3f}s)")
        spock_ok = (code_fx == 0)
    else:
        spock_ok = (code_cur == 0)
    stages.append(("spock check", spock_ok, False))

    # Stage 2: Optional Spock inductive proof
    if a.spock_prove:
        print(f"\n== 2. Spock prove ({a.spock_prove}) ==")
        pr_args = ["prove", spock_file, "--no-cache", "--model", a.spock_prove]
        code_pr, data_pr, raw_pr, secs_pr = run_spock_json(sp, pr_args, spock_dir, a.timeout)
        if code_pr is None or data_pr is None:
            print(f"  {a.spock_prove}: error (exit {code_pr})\n{tail(raw_pr)}")
            stages.append(("spock prove", False, True))
        else:
            kind_pr = (data_pr.get("outcome") or {}).get("kind", "?")
            print(f"  {a.spock_prove}: {kind_pr} · "
                  f"{data_pr.get('proved', 0)}/{data_pr.get('obligations', 0)} obligations ({secs_pr:.3f}s)")
            stages.append(("spock prove", code_pr == 0, False))

    # Stage 3: Spock -> EveryState counterexample bridge
    if trace_cur:
        print(f"\n== 3. Spock -> EveryState bridge ==")
        ok_br, br_lines, rc_br = bridge_replay(es, trace_cur, tla_spec, cfg, fix_cfg, amap, fields, a.timeout)
        for line in br_lines:
            print(line)
        stages.append(("spock->everystate bridge", ok_br, rc_br == 2))

    # Stage 4: EveryState TLA+ check + statechart markup
    print(f"\n== 4. EveryState check ({ENGINE}) ==")
    now = check_rules(es, tla_spec, cfg, a)
    report_rules("current", cfg, now)
    after = None
    if fix_cfg:
        after = check_rules(es, tla_spec, fix_cfg, a)
        report_rules("fixed", fix_cfg, after)
    if a.viz:
        write_chart(a, es, tla_spec, cfg, now, after)
    es_err = bool(after and (now["stop"] or any(r["outcome"] == "not checked" for r in now["rules"].values())))
    es_rc = 2 if es_err else final_code(after or now)
    stages.append(("everystate check", es_rc == 0, es_rc == 2))

    # Stage 5: Optional recorded trace conformance across both engines
    if a.trace or a.good_trace:
        print("\n== 5. Recorded trace conformance ==")
        tr_ok, tr_err = True, False
        cov_flags = []
        if req_actions:
            cov_flags += ["--require-actions", ",".join(req_actions)]
        if req_fields:
            cov_flags += ["--require-fields", ",".join(req_fields)]
        tmp_tr = tempfile.mkdtemp(prefix="pipeline-trace-")
        try:
            if a.trace:
                bad_path = os.path.abspath(a.trace)
                bad_name = os.path.basename(bad_path)
                # Spock trace: buggy admits & breaks (12), fixed rejects (14)
                if sp_model:
                    c1, _, o1, s1 = run_spock_json(sp, ["trace", spock_file, bad_path, "--model", sp_model], spock_dir, a.timeout)
                    ok1 = (c1 == 12)
                    tr_ok = tr_ok and ok1
                    print(f"  spock [{sp_model}] {bad_name}: {'breaks invariant (exit 12)' if ok1 else f'unexpected exit {c1}'} ({s1:.3f}s)")
                if a.spock_fix:
                    c2, _, o2, s2 = run_spock_json(sp, ["trace", spock_file, bad_path, "--model", a.spock_fix, *cov_flags], spock_dir, a.timeout)
                    ok2 = (c2 == 14)
                    tr_ok = tr_ok and ok2
                    print(f"  spock [{a.spock_fix}] {bad_name}: {'rejected (exit 14)' if ok2 else f'unexpected exit {c2}'} ({s2:.3f}s)")
                # EveryState conform on the same recorded trace (converted)
                bad_es = os.path.join(tmp_tr, "bad-es.jsonl")
                write_jsonl(spock_trace_to_everystate(read_jsonl(bad_path), action_map=amap, fields=fields), bad_es)
                ce1, oe1, se1 = run_es_conform(es, bad_es, tla_spec, cfg, a.timeout)
                oke1 = (ce1 == 12)
                tr_ok = tr_ok and oke1
                print(f"  everystate [{os.path.basename(cfg)}] {bad_name}: {'breaks invariant (exit 12)' if oke1 else f'unexpected exit {ce1}'} ({se1:.3f}s)")
                if fix_cfg:
                    ce2, oe2, se2 = run_es_conform(es, bad_es, tla_spec, fix_cfg, a.timeout)
                    oke2 = (ce2 == 20)
                    tr_ok = tr_ok and oke2
                    print(f"  everystate [{os.path.basename(fix_cfg)}] {bad_name}: {'rejected (exit 20)' if oke2 else f'unexpected exit {ce2}'} ({se2:.3f}s)")
            if a.good_trace:
                good_path = os.path.abspath(a.good_trace)
                good_name = os.path.basename(good_path)
                target_sp = a.spock_fix or sp_model
                sp_g_args = ["trace", spock_file, good_path, *cov_flags] + (["--model", target_sp] if target_sp else [])
                cg, _, og, sg = run_spock_json(sp, sp_g_args, spock_dir, a.timeout)
                okg = (cg == 0)
                tr_ok = tr_ok and okg
                print(f"  spock [{target_sp or 'default'}] {good_name}: {'matches (exit 0)' if okg else f'unexpected exit {cg}'} ({sg:.3f}s)")
                good_es = os.path.join(tmp_tr, "good-es.jsonl")
                write_jsonl(spock_trace_to_everystate(read_jsonl(good_path), action_map=amap, fields=fields), good_es)
                target_cfg = fix_cfg or cfg
                ceg, oeg, seg = run_es_conform(es, good_es, tla_spec, target_cfg, a.timeout)
                okeg = (ceg == 0)
                tr_ok = tr_ok and okeg
                print(f"  everystate [{os.path.basename(target_cfg)}] {good_name}: {'conforms (exit 0)' if okeg else f'unexpected exit {ceg}'} ({seg:.3f}s)")
        finally:
            shutil.rmtree(tmp_tr, ignore_errors=True)
        stages.append(("trace conformance", tr_ok, tr_err))

    passed = sum(1 for _, ok, _ in stages if ok)
    any_err = any(err for _, _, err in stages)
    verdict = "PASS" if passed == len(stages) and not any_err else "FAIL"
    print(f"\npipeline: {verdict} · {SPOCK_ENGINE} + {ENGINE} · {passed}/{len(stages)} stages ok")
    if any_err:
        return 2
    return 0 if passed == len(stages) else 1


# ---------- types ----------

def spec_names(es, spec):
    """(variables, [(action, arity)]) from everystate's SANY XML export: kind 3 is a variable, level 2 an action."""
    p = subprocess.run([*es_cmd(es, os.path.dirname(spec), "tla2sany.xml.XMLExporter"), os.path.basename(spec)],
                       capture_output=True, text=True, cwd=os.path.dirname(spec))
    if p.returncode:
        sys.exit(f"cannot read the spec's declarations:\n{tail(p.stdout + p.stderr)}")
    root = os.path.splitext(os.path.basename(spec))[0]
    variables, actions, own = [], [], set()
    tree = ET.fromstring(p.stdout)
    for e in tree.iter("ModuleNode"):  # only the root module's own declarations, not EXTENDS'
        if e.findtext("uniquename") == root:
            own = {r.findtext("UID") for r in e if r.tag.endswith("Ref")}
    for entry in tree.iter("entry"):
        if entry.findtext("UID") not in own:
            continue
        for e in entry:
            if e.tag == "OpDeclNode" and e.findtext("kind") == "3":
                variables.append(e.findtext("uniquename"))
            elif e.tag == "UserDefinedOpKind" and e.findtext("level") == "2":
                actions.append((e.findtext("uniquename"), int(e.findtext("arity") or 0)))
    return variables, actions


def next_names(spec, sections):
    """Names that compose actions rather than being one: the cfg's NEXT and each [][N]_v in the spec."""
    names = {v.split()[0] for k, v in sections if k == "NEXT" and v}
    names |= set(re.findall(r"\[\]\[\s*(\w+)\s*\]_", open(spec).read()))
    return names


def model_values(sections):
    """Model values the cfg declares (`Tabs = {t1, t2}`, `Nil = Nil`)."""
    out = set()
    for k, v in sections:
        if k in ("CONSTANTS", "CONSTANT"):
            for name, rhs in re.findall(r"(\w+)\s*(?:=|<-)\s*(\{[^}]*\}|\w+)", v):
                items = re.findall(r"[A-Za-z_]\w*", rhs) if rhs.startswith("{") else ([rhs] if rhs == name else [])
                out |= {x for x in items if x not in ("TRUE", "FALSE")}
    return out


def ts_type(values, mvs):
    """One TypeScript type covering every value a variable takes in the reachable states."""
    vals = list(values)
    if not vals:
        return "never"
    if all(isinstance(v, bool) for v in vals):
        return "boolean"
    if all(isinstance(v, int) and not isinstance(v, bool) for v in vals):
        return "number"
    if all(isinstance(v, str) for v in vals):
        return " | ".join(json.dumps(x) for x in sorted(set(vals)))
    if all(isinstance(v, dict) for v in vals):
        keys = sorted({k for v in vals for k in v}, key=str)
        if all(isinstance(k, str) and k in mvs for k in keys):  # a function over model values: [t \in Tabs |-> ...]
            inner = ts_type([x for v in vals for x in v.values()], mvs)
            return f"Partial<Record<{' | '.join(json.dumps(k) for k in keys)}, {inner}>>"
        fields = "; ".join(f"{json.dumps(str(k))}: {ts_type([v[k] for v in vals if k in v], mvs)}" for k in keys)
        return "{ " + fields + " }"
    if all(isinstance(v, (tuple, frozenset)) for v in vals):  # a sequence or a set: a JSON array either way
        return f"Array<{ts_type([x for v in vals for x in v], mvs)}>"
    return "unknown"


def cmd_types(a):
    es = engine_path()
    spec = os.path.abspath(a.spec)
    cfg = os.path.abspath(a.config or os.path.splitext(spec)[0] + ".cfg")
    sections = read_cfg(cfg)
    variables, actions = spec_names(es, spec)
    actions = [(n, k) for n, k in actions if n not in next_names(spec, sections)]
    tmp = tempfile.mkdtemp(prefix="tla-types-")
    try:
        c = write_cfg(sections, tmp, "types")
        code, out, _ = run_es(es, spec, c, a.timeout, extra=["-dump", "dot,actionlabels", os.path.join(tmp, "graph")])
        if code != 0 or not os.path.exists(os.path.join(tmp, "graph.dot")):
            sys.exit(f"cannot enumerate the reachable states ({EXIT.get(code, code)}):\n{tail(out)}")
        nodes, _, _ = read_dot(os.path.join(tmp, "graph.dot"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    mvs = model_values(sections)
    param = " | ".join(json.dumps(x) for x in sorted(mvs)) or "string | number"
    name = os.path.basename(spec)
    lines = [f"// Generated by tla_chart.py types from {name} and {os.path.basename(cfg)} ({ENGINE}). Do not edit:",
             "// regenerate when the spec changes. Value types are the values each variable takes in the reachable",
             "// states at the cfg's bounds. A Step is one line of an `everystate conform` trace.",
             "export interface State {"]
    lines += [f"  {v}: {ts_type([s[v] for s in nodes.values() if v in s], mvs)};" for v in variables]
    lines += ["}", "export type Step ="]
    lines += [f"  | {{ action: {json.dumps(n)}; params?: [{', '.join([param] * k)}]; state?: Partial<State> }}"
              for n, k in actions] or ["  never"]
    lines[-1] += ";"
    lines += ["export type Action = Step[\"action\"];",
              "/** The first line of a trace: the initial state, with no action. */",
              "export type Initial = { action?: undefined; state: Partial<State> };", ""]
    text = "\n".join(lines)
    if a.o:
        with open(a.o, "w") as f:
            f.write(text)
        print(f"types: {a.o} ({len(variables)} variables, {len(actions)} actions, {len(nodes)} states)", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--version", action="version", version=f"tla_chart {VERSION} ({ENGINE}, {SPOCK_ENGINE})")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("spec")
    r.add_argument("--config")
    r.add_argument("--require-rule", action="append", default=[], metavar="NAME",
                   help="require this inventoried INVARIANT or PROPERTY in the config; repeat for each")
    r.add_argument("--chart", default="ui", help="variable mapping each actor to its statechart node (default ui)")
    r.add_argument("--viz", help="the statechart drawn before modeling")
    r.add_argument("--fix", help="config of the fixed model, same spec")
    r.add_argument("-o", help="output chart (default CHART.checked.viz)")
    r.add_argument("--timeout", type=int, default=300, help="seconds per check before its rules count as not checked")
    r.add_argument("--graph-limit", type=int, default=20000, help="largest state graph compared with the chart")
    lg = sub.add_parser("log")
    lg.add_argument("trace")
    lg.add_argument("--chart", default="ui")
    cf = sub.add_parser("conform", help="check a recorded run against the spec; other options go to everystate conform")
    cf.add_argument("trace")
    cf.add_argument("spec")
    cf.add_argument("--config")
    ty = sub.add_parser("types", help="TypeScript types for trace lines and variable values, from the spec")
    ty.add_argument("spec")
    ty.add_argument("--config")
    ty.add_argument("-o", help="write here instead of stdout")
    ty.add_argument("--timeout", type=int, default=300)
    eng = sub.add_parser("engine", help="print the pinned everystate and/or spock binary, caching once")
    eng.add_argument("--spock", action="store_true", help="print the pinned spock binary")
    eng.add_argument("--all", action="store_true", help="print both everystate and spock binaries")
    br = sub.add_parser("bridge", help="export a Spock counterexample and replay it in EveryState conform")
    br.add_argument("spock_spec", help="the .spock file")
    br.add_argument("tla_spec", help="the .tla file")
    br.add_argument("--model", help="Spock model to check (defaults to the spec's single model)")
    br.add_argument("--config", help="baseline TLA+ .cfg (default SPEC.cfg)")
    br.add_argument("--fix", help="fixed TLA+ .cfg that must reject the counterexample")
    br.add_argument("--action-map", action="append", default=[], metavar="SPOCK=TLA",
                    help="map Spock action name to TLA+ action name; repeat as needed")
    br.add_argument("--fields", action="append", default=[], metavar="F1,F2",
                    help="state fields to carry into EveryState conform (default: scalar int/bool fields)")
    br.add_argument("-o", help="save the converted EveryState JSONL trace here")
    br.add_argument("--timeout", type=int, default=300)
    pl = sub.add_parser("pipeline", help="run Spock check/prove, bridge counterexample to EveryState, check TLA+ & viz, and check traces")
    pl.add_argument("spec", help="the .tla file")
    pl.add_argument("--spock", required=True, help="the .spock file")
    pl.add_argument("--config", help="baseline TLA+ .cfg (default SPEC.cfg)")
    pl.add_argument("--fix", help="fixed TLA+ .cfg")
    pl.add_argument("--spock-model", help="baseline/buggy Spock model name")
    pl.add_argument("--spock-fix", help="fixed Spock model name")
    pl.add_argument("--spock-prove", help="Spock model name for unbounded inductive proof (Z3)")
    pl.add_argument("--require-rule", action="append", default=[], metavar="NAME",
                    help="require this inventoried INVARIANT or PROPERTY in the TLA+ config; repeat for each")
    pl.add_argument("--chart", default="ui", help="variable mapping each actor to its statechart node (default ui)")
    pl.add_argument("--viz", help="the statechart drawn before modeling")
    pl.add_argument("-o", help="output chart (default CHART.checked.viz)")
    pl.add_argument("--action-map", action="append", default=[], metavar="SPOCK=TLA",
                    help="map Spock action name to TLA+ action name; repeat as needed")
    pl.add_argument("--fields", action="append", default=[], metavar="F1,F2",
                    help="state fields to carry into EveryState conform (default: scalar int/bool fields)")
    pl.add_argument("--trace", help="known-bad recorded JSONL trace (must break baseline and be rejected by fix)")
    pl.add_argument("--good-trace", help="known-good recorded JSONL trace (must match fixed model)")
    pl.add_argument("--require-actions", action="append", default=[], metavar="A1,A2",
                    help="coverage gate for spock trace: required actions")
    pl.add_argument("--require-fields", action="append", default=[], metavar="F1,F2",
                    help="coverage gate for spock trace: required observed state fields")
    pl.add_argument("--timeout", type=int, default=300)
    pl.add_argument("--graph-limit", type=int, default=20000)
    a, rest = ap.parse_known_args()
    if rest and a.cmd != "conform":
        ap.error(f"unrecognized arguments: {' '.join(rest)}")
    if a.cmd == "engine":
        if a.all:
            print(f"everystate: {engine_path()}")
            print(f"spock: {spock_path()}")
        elif a.spock:
            print(spock_path())
        else:
            print(engine_path())
        return 0
    if a.cmd == "bridge":
        return cmd_bridge(a)
    if a.cmd == "pipeline":
        return cmd_pipeline(a)
    if a.cmd == "conform":
        return cmd_conform(a, rest)
    if a.cmd == "types":
        return cmd_types(a)
    return cmd_run(a) if a.cmd == "run" else cmd_log(a)

if __name__ == "__main__":
    sys.exit(main())
