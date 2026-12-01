#!/bin/bash
# Startet vsftpd (Hintergrund) und sshd (Vordergrund, Logs via -e in docker logs).
set -e
vsftpd /etc/vsftpd.conf &
exec /usr/sbin/sshd -D -e
