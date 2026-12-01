# scripts/

Pentest-/Lab-Skripte. Die Python-Skripte sind für die Ausführung **innerhalb
des `kali`-Containers** gedacht (`./lab.sh shell`, dort unter `/root/scripts`),
weil nur von dort aus die Ziele per Docker-DNS erreichbar sind: `target`,
`dvwa`, `juiceshop`, `iot`, `vuln-ssh` (je nach aktivem Profil) und per VPN
echte HTB-Machines.

Angriffe werden nach `data/events.jsonl` protokolliert und erscheinen live im
[Dashboard](../dashboard/).

| Skript | Zweck |
|---|---|
| `nmap_scan.sh [ZIEL] [DATEI]` | `nmap -A` gegen ein Ziel (Standard: `target`; für HTB die Machine-IP übergeben) |
| `sniff.sh [DAUER] [FILTER …]` | tcpdump-Mitschnitt des Angreifer-Verkehrs → `data/captures/` (siehe [Traffic mitschneiden](../README.md#traffic-mitschneiden)) |
| `connect_htb.sh` | Baut die OpenVPN-Verbindung zu Hack The Box auf (`.ovpn` aus `kali/vpn/`) |
| `python/lab_events.py` | Schreibt strukturierte Angriffs-Events nach `data/events.jsonl` (Modul + CLI; von den Skripten genutzt) |
| `python/wordlist_generator.py` | Test-Wordlist erzeugen (echtes Passwort + Zufalls-Decoys) |
| `python/login_bruteforce_http_post_DVWA.py` | Brute-Force gegen DVWA-Login (Security-Level „low") |
| `python/login_ssh.py` | Interaktiver SSH-Login gegen `target`/`vuln-ssh`, optional mit `apt upgrade` |
| `python/crypt_file.py encrypt\|decrypt DATEI` | Datei symmetrisch ver-/entschlüsseln (Fernet) |

Die `.sh`- und Python-Skripte unterstützen `--help`/Argumente für die
vollständigen Optionen. `nmap_scan.sh`, `login_ssh.py` und der DVWA-Bruteforce
loggen Start/Erfolg/Fehlschlag automatisch als Event.
