# Al4k1xkali — Pentest-Lab in Docker Compose

Isoliertes Lab zum Üben von Pentesting-Grundlagen: ein immer laufender
Kali-Angreifer, umschaltbare Angriffsziele (SSH-Ziel, DVWA, OWASP Juice Shop,
ein verwundbares SSH/FTP-Ziel und ein simuliertes IoT-Gerät) und ein
Echtzeit-Dashboard, alle im selben Docker-Netzwerk. Angriffe lassen sich als
pcap mitschneiden; der Kali-Container kann zusätzlich per OpenVPN mit Hack The
Box verbunden werden, um echte Machines anzugreifen.

## Services

| Service | Profil | Rolle |
|---|---|---|
| `kali`      | — (immer an) | Angreifer (nmap, hydra, metasploit, openvpn, Python-Skripte aus `scripts/`) |
| `dashboard` | — (immer an) | Echtzeit-Dashboard, `http://localhost:8080` |
| `target`    | `base`   | Einfaches SSH-Ziel |
| `dvwa`      | `base`   | Damn Vulnerable Web Application (`http://localhost`) |
| `juiceshop` | `juice`  | OWASP Juice Shop (`http://localhost:3000`) |
| `vuln-ssh`  | `sshftp` | Verwundbares SSH/FTP-Ziel (schwache Creds, anon FTP) |
| `iot`       | `iot`    | Simuliertes IoT-Gerät (Web-Admin `http://localhost:8081` + Telnet) |
| `sniffer`   | `sniff`  | Traffic-Sniffer: schneidet den Verkehr eines Ziels als pcap mit |

Profile mit `./lab.sh up base juice iot sshftp` zuschalten (siehe unten).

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

## Dashboard

Unter `http://localhost:8080` zeigt das [Dashboard](dashboard/README.md) in
Echtzeit, welche Instanzen laufen, welche Angriffe stattfinden (aus den
Skript-Events **und** dem Parsen der Ziel-Logs), die pcap-Mitschnitte und einen
`obsidian://`-Link zur passenden Wissensnotiz je Angriffstyp. Vault-Name und
Notiz-Ordner werden in `.env` gesetzt (`OBSIDIAN_*`).

## Gegen eine echte HTB-Machine testen

1. Eigene VPN-Konfiguration von https://app.hackthebox.com/access herunterladen
   (Starting Point, eine Machine oder ein Pro Lab — jeweils eigene `.ovpn`-Datei).
2. Datei nach `kali/vpn/` legen (ist in `.gitignore`, wird nie committed).
3. Lab starten (siehe oben), dann in einer eigenen Shell/Fenster:
   ```bash
   docker compose exec kali scripts/connect_htb.sh
   ```
4. In einer zweiten Shell gegen die Ziel-IP der Machine arbeiten:
   ```bash
   ./lab.sh shell
   scripts/nmap_scan.sh 10.10.11.XXX
   ```

## Traffic mitschneiden

Die Docker-Bridge isoliert Unicast zwischen Containern — ein einfacher Sniffer
daneben sähe den Verkehr *zwischen* Instanzen nicht. Zwei Wege:

**A) Angreifer-Sicht (aus kali, on demand):**

```bash
./lab.sh shell
scripts/sniff.sh 30            # 30s alles mitschneiden
scripts/sniff.sh 60 host target  # nur Verkehr zu/von "target"
```

**B) Ziel-Sicht (kompletter Verkehr eines Ziels):** Der `sniffer` teilt die
Netzwerk-Namespace des Ziels `SNIFF_TARGET` (Standard `target`):

```bash
SNIFF_TARGET=dvwa ./lab.sh up base sniff
```

Beide schreiben pcaps nach `data/captures/` (gitignored). Im Dashboard unter
**Mitschnitte** gelistet und per Klick herunterladbar — mit Wireshark öffnen.

## Details

- [`kali/`](kali/README.md) — Angreifer-Container
- [`target/`](target/README.md) — einfaches SSH-Ziel
- [`targets/vuln-ssh/`](targets/vuln-ssh/README.md) — verwundbares SSH/FTP-Ziel
- [`targets/iot/`](targets/iot/README.md) — simuliertes IoT-Gerät
- [`targets/sniffer/`](targets/sniffer/) — Traffic-Sniffer (pcap)
- [`dashboard/`](dashboard/README.md) — Echtzeit-Dashboard (Flask + SSE)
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
