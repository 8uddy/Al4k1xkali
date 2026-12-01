#!/bin/sh
# Schneidet den Verkehr der geteilten Netns (= des Ziels SNIFF_TARGET) mit.
# Rotiert stuendlich in eine neue, zeitgestempelte Datei (begrenzt die Groesse).
set -e
TARGET="${SNIFF_TARGET:-target}"
mkdir -p /data/captures
echo "Sniffer aktiv: Netns von '${TARGET}' -> /data/captures/${TARGET}-*.pcap"
exec tcpdump -i any -U -s 0 -G 3600 \
    -w "/data/captures/${TARGET}-%Y%m%d-%H%M%S.pcap"
