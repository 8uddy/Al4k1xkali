# dashboard/

Leichtgewichtiges Echtzeit-Dashboard für das Lab — läuft immer (kein Profil),
erreichbar unter `http://localhost:${DASHBOARD_PORT:-8080}`.

Stack bewusst schlank: **Flask + Server-Sent-Events (SSE) + Docker-SDK**, Frontend
ist Vanilla-JS (kein Framework).

## Was es zeigt

- **Instanzen** — Status aller Lab-Container (Rolle, running/exited, Ports),
  live über den Docker-Socket.
- **Angriffe** — Live-Timeline aus zwei Quellen:
  1. **Skript-Events** aus `data/events.jsonl` (von den Skripten geschrieben).
  2. **Observed-Events** aus dem Parsen der Ziel-Logs (`docker logs`), z. B.
     `Failed password` (SSH-Bruteforce) oder `GET /ping` (IoT Command Injection).
- **Mitschnitte** — pcap-Dateien aus `data/captures/`, per Klick herunterladbar
  (mit Wireshark öffnen).
- **Wissen** — je Angriffstyp ein `obsidian://`-Deeplink in die eigene
  Obsidian-Wissensbasis (Mapping in `kb_map.json`).

## Endpoints

| Pfad | Zweck |
|---|---|
| `/` | die Dashboard-Seite |
| `/api/status` | Container-Status |
| `/api/events` | letzte Events aus `data/events.jsonl` |
| `/api/captures` | pcap-Mitschnitte in `data/captures/` |
| `/captures/<name>` | pcap-Download |
| `/api/config` | Obsidian-Vault + `kb_map` fürs Frontend |
| `/stream` | SSE: Live-Status + neue Events |

## Konfiguration (über `.env`)

- `DASHBOARD_PORT` — Host-Port (Standard 8080).
- `OBSIDIAN_VAULT_NAME` — exakter Vault-Name (für die `obsidian://`-Links).
- `OBSIDIAN_KB_SUBDIR` — Unterordner im Vault mit den Cybersecurity-Notizen.

`kb_map.json` ordnet Angriffstyp/Tool einem Notiznamen zu — an die eigenen
Notizen anpassen. Der Vault wird **nur verlinkt**, nie gelesen oder geschrieben.

## Hinweis

Das Dashboard mountet den Docker-Socket (read-only), um den Container-Status zu
lesen. Das ist für ein lokales Lab in Ordnung, gibt dem Container aber weit­
reichende Einsicht — nicht in einer produktiven Umgebung einsetzen.
