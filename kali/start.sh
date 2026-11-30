#!/bin/bash
# Baut und startet das komplette Lab (kali, target, dvwa) über docker-compose.
# Von diesem Skript aus eine Ebene hoch ins Repo-Root wechseln.
set -euo pipefail
cd "$(dirname "$0")/.."
docker-compose up -d --build
echo "Lab läuft. Einstieg in Kali: docker-compose exec kali bash"
