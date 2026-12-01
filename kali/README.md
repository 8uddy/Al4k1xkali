# kali/

Kali-Linux-Container (`kalilinux/kali-rolling`) — der Angreifer, läuft immer.
Enthält nmap, hydra, metasploit-framework, tcpdump, OpenVPN und Python 3 inkl.
der Abhängigkeiten aus `../scripts/requirements.txt`.

Gemountete Verzeichnisse:

- `kali-files/` → im Container `/root` (persistente Ablage, z. B. Scan-Ergebnisse,
  Wordlist). Inhalt ist in `.gitignore`.
- `vpn/` → im Container `/root/vpn`. Hier die eigene HTB-`.ovpn`-Datei ablegen
  (ebenfalls in `.gitignore`).
- `../scripts/` → im Container `/root/scripts`.
- `../data/` → im Container `/root/data`. Gemeinsamer Ablageort für den
  Angriffs-Event-Log (`events.jsonl`) und pcap-Mitschnitte (`captures/`), den
  das Dashboard liest. In `.gitignore`.

Einstieg: `./lab.sh shell` (oder `docker compose exec kali bash`)
HTB-Verbindung: `docker compose exec kali scripts/connect_htb.sh`
