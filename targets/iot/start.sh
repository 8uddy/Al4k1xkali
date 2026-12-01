#!/bin/sh
# Startet Telnet (busybox, schwache Creds via /bin/login) und den Web-Admin.
set -e
# Telnet im Hintergrund (Port 23), Login gegen /etc/passwd (admin/admin).
telnetd -F -l /bin/login &
# Web-Admin im Vordergrund (Port 80).
exec python3 /opt/device.py
