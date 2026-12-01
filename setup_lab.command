#!/bin/bash
# Von Finder per Doppelklick gestartet: pusht die lokalen Commits und startet das Lab.
cd "$(dirname "$0")"
set -e

echo "== git push =="
git push origin develop

echo
echo "== docker-compose up -d --build =="
docker-compose up -d --build

echo
echo "== Status =="
docker-compose ps

echo
echo "Fertig. Dieses Fenster kann geschlossen werden."
read -p "Enter zum Schließen ..." _
