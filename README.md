# Al4k1xkali — Pentest-Lab in Docker Compose

Isoliertes Lab zum Üben von Pentesting-Grundlagen: ein Kali-Angreifer, ein
verwundbares Ziel und DVWA, alle im selben Docker-Netzwerk. Der Kali-Container
kann zusätzlich per OpenVPN mit Hack The Box verbunden werden, um echte
Machines anzugreifen.

## Services

| Service | Rolle |
|---|---|
| `kali`   | Angreifer (nmap, hydra, metasploit, openvpn, Python-Skripte aus `scripts/`) |
| `target` | Einfaches SSH-Ziel |
| `dvwa`   | Damn Vulnerable Web Application (verwundbare PHP/MySQL-App) |

## Start (eigenes Lab)

```bash
cp .env.example .env   # eigenes Root-Passwort für "target" eintragen
./kali/start.sh         # oder: docker-compose up -d --build
docker-compose exec kali bash
```

DVWA ist danach unter `http://localhost` erreichbar (Login `admin` / `password`,
Reset der Zugangsdaten siehe unten).

## Gegen eine echte HTB-Machine testen

1. Eigene VPN-Konfiguration von https://app.hackthebox.com/access herunterladen
   (Starting Point, eine Machine oder ein Pro Lab — jeweils eigene `.ovpn`-Datei).
2. Datei nach `kali/vpn/` legen (ist in `.gitignore`, wird nie committed).
3. Lab starten (siehe oben), dann in einer eigenen Shell/Fenster:
   ```bash
   docker-compose exec kali scripts/connect_htb.sh
   ```
4. In einer zweiten Shell gegen die Ziel-IP der Machine arbeiten:
   ```bash
   docker-compose exec kali bash
   scripts/nmap_scan.sh 10.10.11.XXX
   ```

## Details

- [`kali/`](kali/README.md) — Angreifer-Container
- [`target/`](target/README.md) — Ziel-Container
- [`scripts/`](scripts/README.md) — Pentest-/Lab-Skripte

## Änderungen beitragen

`develop` ist geschützt (Branch Protection: Änderungen nur per Pull Request).
Nicht direkt auf `develop` pushen — stattdessen Feature-Branch + PR:

```bash
# Änderungen machen, dann:
scripts/new_pr.sh fix/mein-thema "Kurze Beschreibung der Änderung"
```

Das Skript legt den Feature-Branch an, committet, pusht via SSH und öffnet den
PR (per `gh`, sonst gibt es einen Compare-Link zum Klicken aus).

## ⚠️ Nur für die eigene, isolierte Lab-Umgebung bzw. autorisierte HTB-Ziele

Nicht gegen fremde oder produktive Systeme einsetzen.

## Referenzen

- DVWA Image: https://hub.docker.com/r/vulnerables/web-dvwa
- DVWA Source + Schwachstellen: https://github.com/digininja/DVWA/tree/master/vulnerabilities
- HTB Access/VPN: https://app.hackthebox.com/access
