#!/bin/bash
# On-Demand-Mitschnitt des Angreifer-Verkehrs. Laeuft IM kali-Container.
#
# Nutzung (im kali-Container):
#   scripts/sniff.sh [DAUER_SEK] [tcpdump-FILTER ...]
# Beispiele:
#   scripts/sniff.sh 30                 # 30s alles mitschneiden
#   scripts/sniff.sh 60 host target     # 60s nur Verkehr zu/von "target"
#
# Ergebnis landet in /root/data/captures/ (Host: data/captures/) und ist mit
# Wireshark auf dem Mac zu oeffnen. Das Event erscheint im Dashboard.

set -euo pipefail

DUR="${1:-30}"
shift || true
FILTER="$*"

TS="$(date +%Y%m%d-%H%M%S)"
DIR="/root/data/captures"
OUT="${DIR}/kali-${TS}.pcap"
mkdir -p "$DIR"

LOGGER="$(dirname "$0")/python/lab_events.py"
log() { python3 "$LOGGER" "$@" >/dev/null 2>&1 || true; }

echo "Mitschnitt ${DUR}s -> ${OUT}  (Filter: ${FILTER:-keiner})"
log --tool tcpdump --action capture-start --target "${FILTER:-any}" --result "$(basename "$OUT")" --status info

# timeout beendet tcpdump nach DUR Sekunden; Filter optional als Expression.
timeout "${DUR}" tcpdump -i any -s 0 -w "$OUT" ${FILTER:+$FILTER} || true

PKTS="$(tcpdump -r "$OUT" 2>/dev/null | wc -l | tr -d ' ')"
echo "Fertig: ${OUT}  (${PKTS} Pakete)"
log --tool tcpdump --action capture-done --target "${FILTER:-any}" --result "$(basename "$OUT") (${PKTS} Pakete)" --status success --hits "${PKTS:-0}"
