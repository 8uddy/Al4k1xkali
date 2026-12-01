#!/usr/bin/env bash
# lab.sh — ein Einstiegspunkt fuer das Al4k1xkali-Lab.
#
# kali (Angreifer) laeuft immer. Angriffsziele haengen an Docker-Compose-
# Profilen und starten nur, wenn ihr Profil aktiviert wird.
#
# (bash 3.2 kompatibel, laeuft auch mit dem Standard-bash von macOS.)

set -euo pipefail
cd "$(dirname "$0")"

# docker compose (v2) bevorzugen, sonst docker-compose (v1).
if docker compose version >/dev/null 2>&1; then
    DC=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
    DC=(docker-compose)
else
    echo "Weder 'docker compose' noch 'docker-compose' gefunden." >&2
    exit 1
fi

# Bekannte Profile (key|Beschreibung). Neue Ziele hier eintragen.
PROFILES_INFO="base|target (SSH) + dvwa (Web)  — Basis-Lab
juice|OWASP Juice Shop (Web)
iot|Custom IoT-Geraet (Web-Admin + Telnet)
sshftp|Verwundbarer SSH/FTP-Dienst
sniff|Traffic-Sniffer fuers Ziel SNIFF_TARGET (pcap -> data/captures/)"

# Alle bekannten Profile fuer 'down' (damit auch zugeschaltete Ziele entfernt werden).
ALL_PROFILE_ARGS=(--profile base --profile juice --profile iot --profile sshftp --profile sniff)

usage() {
    cat <<'EOF'
lab.sh — Al4k1xkali-Lab steuern

Nutzung:
  ./lab.sh up [profil ...]   Lab starten (Standard-Profil: base).
                             Weitere Ziele zuschalten, z.B.: ./lab.sh up base juice iot
  ./lab.sh down              Alles stoppen und entfernen
  ./lab.sh status            Status aller Container
  ./lab.sh targets           Verfuegbare Profile/Ziele auflisten
  ./lab.sh shell             In den kali-Container (bash)
  ./lab.sh logs [service]    Logs folgen (optional nur ein Service)
  ./lab.sh help              Diese Hilfe
EOF
}

cmd_up() {
    local profiles=("$@")
    [ ${#profiles[@]} -eq 0 ] && profiles=(base)
    local args=()
    local p
    for p in "${profiles[@]}"; do
        args+=(--profile "$p")
    done
    echo "== Lab starten (Profile: ${profiles[*]}) =="
    "${DC[@]}" "${args[@]}" up -d --build
    echo
    "${DC[@]}" "${args[@]}" ps
    echo
    echo "Einstieg Kali:  ./lab.sh shell    |    Dashboard: http://localhost:${DASHBOARD_PORT:-8080}"
}

cmd_down()   { echo "== Lab stoppen =="; "${DC[@]}" "${ALL_PROFILE_ARGS[@]}" down; }
cmd_status() { "${DC[@]}" ps -a; }
cmd_shell()  { "${DC[@]}" exec kali bash; }
cmd_logs()   { if [ $# -gt 0 ]; then "${DC[@]}" logs -f "$1"; else "${DC[@]}" logs -f; fi; }

cmd_targets() {
    echo "Verfuegbare Profile / Ziele:"
    printf '%s\n' "$PROFILES_INFO" | while IFS='|' read -r p d; do
        [ -z "$p" ] && continue
        printf "  %-8s %s\n" "$p" "$d"
    done
    echo
    echo "Beispiel:  ./lab.sh up base juice"
}

case "${1:-help}" in
    up)      shift; cmd_up "$@" ;;
    down)    cmd_down ;;
    status)  cmd_status ;;
    targets) cmd_targets ;;
    shell)   cmd_shell ;;
    logs)    shift; cmd_logs "$@" ;;
    help|-h|--help) usage ;;
    *) echo "Unbekannter Befehl: $1" >&2; echo; usage; exit 1 ;;
esac
