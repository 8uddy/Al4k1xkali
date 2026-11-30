#!/bin/bash
# Verbindet den kali-Container per OpenVPN mit Hack The Box.
#
# Voraussetzung: eigene .ovpn-Datei von https://app.hackthebox.com/access
# herunterladen und unter kali/vpn/ ablegen (wird nie committed).
#
# Nutzung (im kali-Container, läuft im Vordergrund -> eigene Shell/Fenster nutzen):
#   docker-compose exec kali scripts/connect_htb.sh

set -euo pipefail

VPN_DIR="${1:-/root/vpn}"
CONFIG="$(find "$VPN_DIR" -maxdepth 1 -name '*.ovpn' | head -n1)"

if [ -z "$CONFIG" ]; then
    echo "Keine .ovpn-Datei in $VPN_DIR gefunden." >&2
    echo "Unter https://app.hackthebox.com/access herunterladen und dort ablegen." >&2
    exit 1
fi

echo "Verbinde mit $CONFIG ..."
openvpn --config "$CONFIG"
