#!/bin/bash
# Feature-Branch-Workflow fuer den geschuetzten Branch "develop".
#
# Statt direkt auf develop zu pushen (verletzt die Branch-Protection), legt
# dieses Skript einen Feature-Branch an, committet die aktuellen Aenderungen,
# pusht via SSH und oeffnet einen Pull Request.
#
# Nutzung:
#   scripts/new_pr.sh <branch-name> "<commit-nachricht>"
# Beispiel:
#   scripts/new_pr.sh fix/nmap-timeout "nmap: Timeout erhoehen"
#
# Ohne installiertes/authentifiziertes gh wird stattdessen ein fertiger
# Compare-Link ausgegeben, mit dem der PR per Klick im Browser erstellt wird.

set -e
cd "$(dirname "$0")/.."

BASE="develop"
BRANCH="$1"
MSG="$2"

if [ -z "$BRANCH" ] || [ -z "$MSG" ]; then
  echo "Nutzung: scripts/new_pr.sh <branch-name> \"<commit-nachricht>\"" >&2
  exit 1
fi

# Remote auf SSH sicherstellen.
if git remote get-url origin | grep -q '^https://github.com/'; then
  SLUG="$(git remote get-url origin | sed -E 's#https://github.com/([^/]+/[^/.]+)(\.git)?#\1#')"
  git remote set-url origin "git@github.com:${SLUG}.git"
  echo "Remote auf SSH umgestellt: git@github.com:${SLUG}.git"
fi
SLUG="$(git remote get-url origin | sed -E 's#git@github.com:([^/]+/[^/.]+)(\.git)?#\1#')"

# Feature-Branch anlegen (oder wechseln), falls noch nicht aktiv.
CUR="$(git branch --show-current)"
if [ "$CUR" != "$BRANCH" ]; then
  git checkout -b "$BRANCH" 2>/dev/null || git checkout "$BRANCH"
fi

# Aenderungen committen (nur wenn es welche gibt).
git add -A
if ! git diff --cached --quiet; then
  git commit -m "$MSG"
else
  echo "Keine Aenderungen zum Committen."
fi

echo "== push via SSH =="
git push -u origin "$BRANCH"

echo
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  echo "== PR via gh =="
  gh pr create --base "$BASE" --head "$BRANCH" --title "$MSG" --fill || \
    gh pr create --base "$BASE" --head "$BRANCH" --title "$MSG" --body "$MSG"
  gh pr view --web 2>/dev/null || true
else
  echo "== PR oeffnen (gh nicht verfuegbar) =="
  echo "Im Browser oeffnen:"
  echo "  https://github.com/${SLUG}/compare/${BASE}...${BRANCH}?expand=1"
fi
