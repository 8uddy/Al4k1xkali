#!/bin/bash
# Scannt ein Ziel im Pentest-Lab-Netzwerk mit nmap -A.
#
# Nutzung: ./nmap_scan.sh [ZIEL] [AUSGABEDATEI]
#   ZIEL          Hostname oder IP im docker-compose-Netzwerk (Standard: target)
#   AUSGABEDATEI  Pfad zur Ergebnisdatei (Standard: nmap_scan_results.txt)
#
# Läuft innerhalb des kali-Containers (docker-compose exec kali bash),
# dort ist "target" per Docker-DNS auflösbar.

set -euo pipefail

TARGET="${1:-target}"
OUTPUT_FILE="${2:-nmap_scan_results.txt}"

if ! command -v nmap >/dev/null 2>&1; then
    echo "nmap ist nicht installiert." >&2
    exit 1
fi

echo "Starte Scan von $TARGET ..."
nmap -v -A "$TARGET" | tee "$OUTPUT_FILE"
echo "Fertig. Ergebnisse: $OUTPUT_FILE"
