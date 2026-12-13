#!/usr/bin/env bash
# Link the skill into ~/.claude/skills and the weekly update timer into systemd --user. Safe to run again.
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"
link() { mkdir -p "$(dirname "$2")"; ln -sfn "$1" "$2"; echo "$2 -> $1"; }
link "$P/skill" ~/.claude/skills/review-sweep
link "$P/commands" ~/.claude/commands/review-sweep  # /review-sweep:<subcommand>
if [ "${1:-}" != "--no-timer" ] && command -v systemctl >/dev/null; then
  for u in "$P"/systemd/*.service "$P"/systemd/*.timer; do link "$u" ~/.config/systemd/user/"$(basename "$u")"; done
  systemctl --user daemon-reload && systemctl --user enable --now review-sweep-update.timer
fi
