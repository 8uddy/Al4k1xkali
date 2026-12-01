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

`kali` läuft immer. Die Angriffsziele hängen an **Docker-Compose-Profilen** und
starten nur, wenn ihr Profil aktiviert wird. Gesteuert wird alles über `lab.sh`:

```bash
cp .env.example .env     # eigenes Root-Passwort für "target" eintragen
./lab.sh up              # startet kali + Basis-Ziele (target, dvwa)
./lab.sh shell           # in den kali-Container
```

Weitere Profile zuschalten, Status ansehen, stoppen:

```bash
./lab.sh targets         # verfügbare Profile/Ziele auflisten
./lab.sh up base juice   # Basis-Lab + OWASP Juice Shop
./lab.sh status          # Container-Status
./lab.sh down            # alles stoppen
```

DVWA ist bei aktivem `base`-Profil unter `http://localhost` erreichbar
(Login `admin` / `password`, Reset der Zugangsdaten siehe unten).

Jeder Angriff der mitgelieferten Skripte wird in `data/events.jsonl` protokolliert
(Grundlage für das Echtzeit-Dashboard).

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
