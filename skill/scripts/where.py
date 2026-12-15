#!/usr/bin/env python3
"""Where does this branch stand in the review-sweep pipeline?

    where.py [--base REF] [--branch NAME]     print the stage table and the next step
    where.py mark reviewed|tests [--sha SHA]  write a marker (default sha: HEAD)

Run it from the project folder. It reads git, and `ledgerdemain` and `openspec` when they
are installed. It writes only markers, inside the git dir, so nothing is committed.
Standard library only.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone

DONE, NOT, UNKNOWN, NA = "done", "not done", "unknown", "n/a"

# Each stage row and the step that moves it forward.
NEXT = {
    "reviewed": "stage 1 of 8, review — /review-sweep review",
    "findings checked": "stage 1 of 8, review — /review-sweep review (its verify step)",
    "fixed": "stage 2 of 8, fix — /review-sweep fix",
    "tests pass": "stage 2 of 8, fix — /review-sweep fix (run the full suite)",
    "cleaned up": "stage 3 of 8, cleanup — /review-sweep cleanup",
    "specs archived": "stage 4 of 8, specs — /review-sweep specs",
    "pushed": "stage 5 of 8, record, then push — /review-sweep record",
    "outside review": "stage 6 of 8, push — /review-sweep push (Greptile only if the user asks)",
    "merged": "stage 7 of 8, merge — the user's act; /review-sweep merge says if it is ready",
    "tidy": "stage 8 of 8, tidy — /review-sweep tidy",
}
# The pipeline stage (number and name) each row belongs to.
STAGE = {"reviewed": "1 review", "findings checked": "1 review", "fixed": "2 fix",
         "tests pass": "2 fix", "cleaned up": "3 cleanup", "specs archived": "4 specs",
         "pushed": "6 push", "outside review": "6 push", "merged": "7 merge", "tidy": "8 tidy"}
REAL = ("real-fixed", "real-deferred")


def git(*args, cwd=None, ok=False):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode and not ok:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip() if r.returncode == 0 else None


def resolve(ref):
    return git("rev-parse", "--verify", "-q", f"{ref}^{{commit}}", ok=True)


def marker_dir():
    d = git("rev-parse", "--git-common-dir")
    return os.path.join(os.path.abspath(d), "review-sweep")


def markers(kind):
    d = marker_dir()
    if not os.path.isdir(d):
        return set()
    return {f[len(kind) + 1:] for f in os.listdir(d) if f.startswith(kind + "-")}


def mark(kind, sha):
    full = resolve(sha) or sys.exit(f"no commit {sha}")
    os.makedirs(marker_dir(), exist_ok=True)
    with open(os.path.join(marker_dir(), f"{kind}-{full}"), "w") as f:
        f.write(datetime.now(timezone.utc).isoformat(timespec="seconds") + "\n")
    print(f"marked {kind} at {full[:8]}")


def default_branch():
    """(local default name, remote default ref or None)."""
    head = git("symbolic-ref", "-q", "refs/remotes/origin/HEAD", ok=True)
    if head:
        name = head.rsplit("/", 1)[-1]
        return name, f"origin/{name}"
    for name in ("main", "master"):
        if resolve(name):
            return name, f"origin/{name}" if resolve(f"origin/{name}") else None
    sys.exit("no main or master branch; give --base")


def short(sha):
    return sha[:8] if sha else "-"


def ledger(branch, in_range):
    """Ledger runs for this range, and their findings. None if no ledgerdemain."""
    if not shutil.which("ledgerdemain"):
        return None
    out = subprocess.run(["ledgerdemain", "review", "run", "list"], capture_output=True, text=True)
    if out.returncode:
        return None
    runs, cache = {}, {}
    # shortcut: parses the text columns of `run list` (no --json there); upgrade if it gains one.
    for line in out.stdout.splitlines():
        t = line.split()
        if len(t) < 5 or not t[0].isdigit():
            continue
        for tok in t[5:]:
            ref = tok.split("..")[-1] if ".." in tok else tok
            if tok == branch:
                runs[t[0]] = t[1]
                break
            if ".." in tok or (len(tok) >= 7 and all(c in "0123456789abcdef" for c in tok)):
                if ref not in cache:
                    cache[ref] = resolve(ref)
                if cache[ref] in in_range:
                    runs[t[0]] = t[1]
                    break
    findings = []
    if runs:
        out = subprocess.run(["ledgerdemain", "review", "finding", "list"], capture_output=True, text=True)
        for line in out.stdout.splitlines():
            t = line.split()
            if len(t) > 2 and t[1].startswith("run=") and t[1][4:] in runs:
                findings.append((t[0], t[2], any(x.startswith("fix=") for x in t)))
    return runs, findings


def worktree_of(branch):
    """The folder where `branch` is checked out, or None."""
    path = None
    for line in git("worktree", "list", "--porcelain").splitlines():
        if line.startswith("worktree "):
            path = line[9:]
        elif line == f"branch refs/heads/{branch}":
            return path
    return None


def specs_state(branch):
    if not shutil.which("openspec"):
        return NA, "openspec not installed"
    where = worktree_of(branch)
    if not where:
        return UNKNOWN, f"{branch} is not checked out anywhere"
    if not os.path.isdir(os.path.join(where, "openspec")):
        return NA, "no openspec/ folder"
    r = subprocess.run(["openspec", "list", "--json"], cwd=where, capture_output=True, text=True)
    try:
        changes = json.loads(r.stdout).get("changes", [])
    except ValueError:
        return UNKNOWN, "openspec list --json gave no JSON"
    ready = [c["name"] for c in changes
             if c.get("totalTasks") and c.get("completedTasks") == c.get("totalTasks")]
    if ready:
        return NOT, "all tasks ticked, not archived: " + ", ".join(ready)
    return DONE, f"{len(changes)} active change(s), none finished"


def survey(base_arg=None, branch_arg=None):
    """Return (rows, next_line). Each row is (stage, state, evidence)."""
    branch = branch_arg or git("branch", "--show-current", ok=True) or "HEAD"
    head = resolve(branch) or sys.exit(f"no branch {branch}")
    default, remote_default = default_branch()
    on_default = branch == default

    # Merged into the default branch (the remote one when we are on it).
    targets = [t for t in ([remote_default] + ([] if on_default else [default])) if t]
    merged_into = next((t for t in targets
                        if git("merge-base", "--is-ancestor", head, t, ok=True) is not None), None)

    if base_arg:
        base = resolve(base_arg) or sys.exit(f"no commit {base_arg}")
    else:
        against = remote_default if on_default else default
        base = git("merge-base", head, against, ok=True) if against else head
    in_range = git("rev-list", f"{base}..{head}").split() if base else git("rev-list", head).split()
    rows = []

    def row(stage, state, evidence):
        rows.append((stage, state, evidence))

    # Tidy: local branches merged into the default branch, and their worktrees.
    into = default if resolve(default) else remote_default
    left = [b for b in git("branch", "--merged", into, "--format=%(refname:short)").splitlines()
            if b not in (default, branch) and not b.startswith("(")]
    wts = [b for b in left if worktree_of(b)]
    tidy = (NOT, f"{len(left)} merged branch(es), {len(wts)} with a worktree: "
            + ", ".join(left[:5]) + (" ..." if len(left) > 5 else "")) if left else (DONE, "no merged branches left")

    if not in_range or (merged_into and not on_default):
        why = f"merged into {merged_into}" if merged_into else f"no commits past {short(base)}"
        for stage in list(NEXT)[:-2]:
            row(stage, NA, why)
        row("merged", DONE if merged_into else NA, why)
        row("tidy", *tidy)
        return rows, next_line(rows)

    led = ledger(branch, set(in_range))
    runs, findings = led if led else ({}, [])
    ledger_note = ("no ledgerdemain" if led is None
                   else f"ledger runs {', '.join(sorted(runs, key=int))}" if runs else "no ledger runs for this range")

    # Reviewed: newest review marker inside the range, or ledger runs.
    rev = next((c for c in in_range if c in markers("reviewed")), None)
    if rev:
        row("reviewed", DONE, f"marker at {short(rev)}; {ledger_note}")
    elif runs:
        row("reviewed", DONE, ledger_note)
    else:
        row("reviewed", NOT, f"no review marker in {short(base)}..{short(head)}; {ledger_note}")

    # Findings checked: nothing left unverified (only the ledger knows).
    if runs:
        unv = [f[0] for f in findings if f[1] == "unverified"]
        row("findings checked", NOT if unv else DONE,
            f"{len(unv)} unverified: {', '.join(unv[:8])}" if unv else f"{len(findings)} finding(s), all checked")
    else:
        row("findings checked", UNKNOWN, ledger_note)

    since = in_range[:in_range.index(rev)] if rev else in_range  # commits after the review
    if runs:
        open_ = [f[0] for f in findings if f[1] in REAL and not f[2]]
        row("fixed", NOT if open_ else DONE,
            f"real findings with no fix: {', '.join(open_[:8])}" if open_ else "every real finding has a fix")
    elif rev:
        row("fixed", DONE if since else NOT, f"{len(since)} commit(s) since the review")
    else:
        row("fixed", NOT, "not reviewed yet")

    # Tests: a green full-suite marker at the tip.
    green = markers("tests")
    if head in green:
        row("tests pass", DONE, f"green marker at {short(head)}")
    else:
        old = next((c for c in in_range if c in green), None)
        row("tests pass", NOT, f"last green at {short(old)}, {in_range.index(old)} commit(s) ago"
            if old else "no green marker in this range")

    # Cleaned up: a `cleanup:` commit after the review.
    subjects = dict(line.split(" ", 1) for line in git("log", "--format=%H %s", f"{base}..{head}").splitlines()
                    if " " in line) if base else {}
    is_clean = lambda c: subjects.get(c, "").startswith("cleanup:")
    clean = next((c for c in since if is_clean(c)), None)
    # A cleanup already made counts even if a later fix round moved the review marker past it:
    # cleanup runs once per PR, not once per review round.
    earlier = None if clean else next((c for c in subjects if is_clean(c)), None)
    row("cleaned up", DONE if clean or earlier else NOT,
        f"cleanup commit {short(clean)}" if clean else
        f"cleanup commit {short(earlier)}, before the last review" if earlier else
        "no `cleanup:` commit in this range")

    row("specs archived", *specs_state(branch))

    # Pushed: not ahead of the upstream, or some remote branch holds the tip.
    up = git("rev-parse", "--abbrev-ref", f"{branch}@{{upstream}}", ok=True)
    ahead = int(git("rev-list", "--count", f"{up}..{head}")) if up else None
    remotes = [r for r in git("branch", "-r", "--contains", head, "--format=%(refname:short)").split()
               if not r.endswith("/HEAD")]
    if ahead == 0 or remotes:
        row("pushed", DONE, f"on {', '.join(remotes[:3]) or up}")
    else:
        row("pushed", NOT, f"{ahead} ahead of {up}" if up else "no upstream, no remote holds the tip")

    greps = sorted((r for r, src in runs.items() if src == "greptile"), key=int)
    row("outside review", DONE if greps else UNKNOWN,
        f"Greptile run(s) {', '.join(greps)} in the ledger" if greps else "check with the Greptile MCP")
    row("merged", NOT, f"not in {' or '.join(targets) or default}")
    row("tidy", *tidy)
    return rows, next_line(rows)


def next_line(rows):
    stage = next((s for s, state, _ in rows if state == NOT), None)
    return f"Next: {NEXT[stage]}" if stage else "Next: nothing — every stage is done or out of reach"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", nargs="?", choices=["mark"])
    p.add_argument("kind", nargs="?", choices=["reviewed", "tests"])
    p.add_argument("--sha", default="HEAD")
    p.add_argument("--base", help="start of the range (default: merge-base with main/master)")
    p.add_argument("--branch", help="branch to inspect (default: the current one)")
    a = p.parse_args(argv)
    if a.cmd == "mark":
        if not a.kind:
            p.error("mark needs reviewed or tests")
        return mark(a.kind, a.sha)
    rows, nxt = survey(a.base, a.branch)
    w1, w2 = max(len(r[0]) for r in rows), max(len(r[1]) for r in rows)
    w0 = max(len(s) for s in STAGE.values())
    for stage, state, ev in rows:
        print(f"{STAGE[stage]:<{w0}}  {stage:<{w1}}  {state:<{w2}}  {ev}")
    print(nxt)


if __name__ == "__main__":
    main()
