# review-sweep

A Claude Code skill that runs every code reviewer worth running, in an order, and skips the
ones that only ever found what another reviewer already found. The list was picked by
running 17 reviewers on the same six commits and drawing a chart. One sample. Science,
technically.

## The order

1. `/code-review high` (run on its own; ask for `max` if you want the expensive one)
2. `pr-review-toolkit:silent-failure-hunter`
3. `pr-review-toolkit:pr-test-analyzer`
4. `pr-review-toolkit:comment-analyzer`
5. your project's own reviewer agent, if it has one

Then it merges the repeats, checks each finding, and reports. It does not fix anything
unless you ask.

## The rest of the PR

Reviewing is stage one of eight, because a review that nobody acts on is just reading.

1. review (the order above)
2. fix (tests first, then the full suite)
3. cleanup (`/simplify`, then a cheap second look at what it did)
4. specs (archive finished OpenSpec changes, if you use OpenSpec)
5. record (Backlog tasks, decision log, ledger, if you keep them)
6. push and outside review (it asks first; Greptile only if you say so)
7. merge (yours; it only tells you it is ready)
8. tidy (merged branches and worktrees; it asks before deleting)

Type `/review-sweep` with nothing after it and it works out where your branch stands and
says what comes next, like a satnav that only knows one road. `/review-sweep fix` or
`/review-sweep:fix` (or any stage) jumps straight there. The working-out is a small Python script
(`skill/scripts/where.py`) that reads git and leaves no state file behind, apart from two
markers in `.git` it would rather not mention.

Stages whose tools you do not have skip themselves. It never pushes, merges or deletes
without asking, and never spends money on a review you did not ask for.

## Install

```sh
./install.sh             # skill + a weekly update timer (systemd --user)
./install.sh --no-timer  # skill only
```

Needs Claude Code, the `code-review` skill and the `pr-review-toolkit` plugin.

## It updates itself (a little)

Once a week it checks the reviewers' versions and changelogs and writes what changed into
the skill. The headless run works in its own git worktree on a new branch
`review-sweep-update/<YYYY-MM-DD>` started from local `main`, so your own checkout is left
alone. It never pushes: if it committed something it keeps the branch and tells you to push
it and open a pull request; if there is nothing to update it removes the branch. It refuses
to overwrite an existing branch, including a second run on the same day. It never changes
the order on its own; it proposes, you decide. Ask Claude to "update the review sweep" to
run it by hand.

If [ledgerdemain](https://github.com/RSMaxwell71/ledgerdemain) is installed, the sweep also
records what each reviewer cost and found, which is how this list was chosen in the first
place.

## Warranty

None (MIT). It costs real tokens. `/code-review` at `max` can alone eat a good part of a usage
window.
