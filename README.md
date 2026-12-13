# review-sweep

A Claude Code skill that runs every code reviewer worth running, in an order, and skips the
ones that only ever found what another reviewer already found. The list was picked by
running 17 reviewers on the same six commits and drawing a chart. One sample. Science,
technically.

## The order

1. `/code-review max` (expensive, thorough, run on its own)
2. `pr-review-toolkit:silent-failure-hunter`
3. `pr-review-toolkit:pr-test-analyzer`
4. `pr-review-toolkit:comment-analyzer`
5. your project's own reviewer agent, if it has one

Then it merges the repeats, checks each finding, and reports. It does not fix anything
unless you ask.

## Install

```sh
./install.sh             # skill + a weekly update timer (systemd --user)
./install.sh --no-timer  # skill only
```

Needs Claude Code, the `code-review` skill and the `pr-review-toolkit` plugin.

## It updates itself (a little)

Once a week it checks the reviewers' versions and changelogs and writes what changed into
the skill. It never changes the order on its own; it proposes, you decide. Ask Claude to
"update the review sweep" to run it by hand.

If [ledgerdemain](https://github.com/RSMaxwell71/ledgerdemain) is installed, the sweep also
records what each reviewer cost and found, which is how this list was chosen in the first
place.

## Warranty

None (MIT). It costs real tokens. `/code-review max` alone can eat a good part of a usage
window.
