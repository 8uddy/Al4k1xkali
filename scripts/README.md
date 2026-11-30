# scripts/

Pentest-/Lab-Skripte. Die Python-Skripte sind für die Ausführung **innerhalb
des `kali`-Containers** gedacht (`docker-compose exec kali bash`, dort unter
`/root/scripts`), weil nur von dort aus `target`, `dvwa` (und per VPN echte
HTB-Machines) erreichbar sind.

| Skript | Zweck |
|---|---|
| `nmap_scan.sh [ZIEL] [DATEI]` | `nmap -A` gegen ein Ziel (Standard: `target`; für HTB die Machine-IP übergeben) |
| `connect_htb.sh` | Baut die OpenVPN-Verbindung zu Hack The Box auf (`.ovpn` aus `kali/vpn/`) |
| `python/wordlist_generator.py` | Test-Wordlist erzeugen (echtes Passwort + Zufalls-Decoys) |
| `python/login_bruteforce_http_post_DVWA.py` | Brute-Force gegen DVWA-Login (Security-Level „low") |
| `python/login_ssh.py` | Interaktiver SSH-Login gegen `target`, optional mit `apt upgrade` |
| `python/crypt_file.py encrypt\|decrypt DATEI` | Datei symmetrisch ver-/entschlüsseln (Fernet) |

Alle Skripte unterstützen `--help` für die vollständigen Optionen.
