# kali/

Kali-Linux-Container (`kalilinux/kali-rolling`) mit nmap, hydra,
metasploit-framework, OpenVPN und Python 3 inkl. der Abhängigkeiten aus
`../scripts/requirements.txt`.

- `kali-files/` → im Container als `/root` gemountet (persistente Ablage,
  z. B. Scan-Ergebnisse, Wordlist). Inhalt ist in `.gitignore`.
- `vpn/` → im Container als `/root/vpn` gemountet. Hier die eigene
  HTB-`.ovpn`-Datei ablegen (ebenfalls in `.gitignore`).
- `../scripts/` → im Container als `/root/scripts` gemountet.

Einstieg: `docker-compose exec kali bash`
HTB-Verbindung: `docker-compose exec kali scripts/connect_htb.sh`
