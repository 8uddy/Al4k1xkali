#!/bin/bash
# Von Finder per Doppelklick gestartet: startet das Lab.
# Hinweis: develop ist geschuetzt -> nicht mehr direkt pushen.
# Fuer Code-Aenderungen: scripts/new_pr.sh <branch> "<nachricht>" (Feature-Branch + PR).
cd "$(dirname "$0")"
set -e

echo "== docker-compose up -d --build =="
docker-compose up -d --build

echo
echo "== Status =="
docker-compose ps

echo
echo "Fertig. Dieses Fenster kann geschlossen werden."
read -p "Enter zum Schliessen ..." _
