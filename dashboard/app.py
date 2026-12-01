#!/usr/bin/env python3
"""Al4k1xkali-Dashboard — leichtgewichtiges Echtzeit-Dashboard fuer das Lab.

Zeigt live:
  * Instanz-Status (welche Container laufen), via Docker-Socket.
  * Angriffe aus data/events.jsonl (von den Lab-Skripten geschrieben).
  * "beobachtete" Angriffe aus den Ziel-Logs (SSH-Fehlversuche, Web-Logins).
  * passende Obsidian-Wissensnotiz je Angriffstyp.

Bewusst schlank: Flask + Server-Sent-Events (SSE) + Docker-SDK, kein Frontend-
Framework. Nur fuer die lokale Lab-Umgebung gedacht.
"""
import json
import os
import queue
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import docker
from flask import Flask, Response, jsonify, send_from_directory

APP_DIR = Path(__file__).resolve().parent
EVENTS_FILE = Path(os.environ.get("LAB_EVENTS_FILE", "/data/events.jsonl"))
PROJECT = os.environ.get("COMPOSE_PROJECT", "al4k1xkali")
OBSIDIAN_VAULT = os.environ.get("OBSIDIAN_VAULT_NAME", "Obsidian Vault")
OBSIDIAN_SUBDIR = os.environ.get("OBSIDIAN_KB_SUBDIR", "Cybersecurity")

app = Flask(__name__, static_folder=str(APP_DIR / "static"))

# --- Rollen & Log-Muster -------------------------------------------------------

# Service-Name -> (Rolle, Typ) fuer die Anzeige.
ROLES = {
    "kali": ("Angreifer", "attacker"),
    "dashboard": ("Dashboard", "infra"),
    "target": ("SSH-Ziel", "target"),
    "dvwa": ("Web-Ziel (DVWA)", "target"),
    "juiceshop": ("Web-Ziel (Juice Shop)", "target"),
    "iot": ("IoT-Geraet", "target"),
    "vuln-ssh": ("SSH/FTP-Ziel", "target"),
    "sniffer": ("Traffic-Sniffer", "infra"),
}

CAPTURES_DIR = Path(os.environ.get("CAPTURES_DIR", "/data/captures"))

# Muster, die in Ziel-Logs auf einen Angriff hindeuten.
# (regex, attack_type, kurze Beschreibung)
LOG_PATTERNS = [
    (re.compile(r"Failed password", re.I), "ssh-bruteforce", "SSH: fehlgeschlagener Login"),
    (re.compile(r"Invalid user", re.I), "ssh-bruteforce", "SSH: ungueltiger Benutzer"),
    (re.compile(r"Accepted password", re.I), "ssh-login", "SSH: erfolgreicher Login"),
    (re.compile(r"authentication failure", re.I), "ssh-bruteforce", "SSH: Auth-Fehler"),
    (re.compile(r"POST /login", re.I), "web-bruteforce", "Web: Login-Versuch"),
    (re.compile(r"GET /ping", re.I), "command-injection", "IoT: Ping-Diagnose aufgerufen"),
]

# --- SSE-Broadcast -------------------------------------------------------------

subscribers: set = set()
subscribers_lock = threading.Lock()


def broadcast(message: dict) -> None:
    data = json.dumps(message, ensure_ascii=False)
    with subscribers_lock:
        for q in list(subscribers):
            try:
                q.put_nowait(data)
            except queue.Full:
                pass


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --- Docker-Status -------------------------------------------------------------

def docker_client():
    try:
        return docker.from_env()
    except Exception:
        return None


def container_status() -> list:
    client = docker_client()
    if client is None:
        return []
    result = []
    try:
        containers = client.containers.list(
            all=True, filters={"label": f"com.docker.compose.project={PROJECT}"}
        )
    except Exception:
        return []
    for c in containers:
        service = c.labels.get("com.docker.compose.service", c.name)
        role, kind = ROLES.get(service, ("Unbekannt", "target"))
        ports = []
        try:
            for cport, hostbinds in (c.attrs["NetworkSettings"]["Ports"] or {}).items():
                if hostbinds:
                    ports.append(f"{hostbinds[0]['HostPort']}->{cport}")
                else:
                    ports.append(cport)
        except Exception:
            pass
        result.append({
            "name": c.name,
            "service": service,
            "role": role,
            "kind": kind,
            "state": c.status,  # running / exited / ...
            "ports": ports,
        })
    result.sort(key=lambda x: (x["kind"] != "attacker", x["service"]))
    return result


# --- Hintergrund-Threads -------------------------------------------------------

def read_recent_events(limit: int = 50) -> list:
    if not EVENTS_FILE.exists():
        return []
    try:
        lines = EVENTS_FILE.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    events = []
    for line in lines[-limit:]:
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return events


def watch_events_file() -> None:
    """Folgt data/events.jsonl per Poll und broadcastet neue Zeilen.

    Bewusst per Groessen-Poll (nicht readline auf offenem Handle): auf
    Bind-Mounts (macOS/virtiofs) werden externe Appends an einem offen
    gehaltenen Handle sonst nicht zuverlaessig sichtbar.
    """
    pos = 0
    try:
        if EVENTS_FILE.exists():
            pos = EVENTS_FILE.stat().st_size  # nur Neues ab Start streamen
    except OSError:
        pos = 0
    while True:
        try:
            if EVENTS_FILE.exists():
                size = EVENTS_FILE.stat().st_size
                if size < pos:          # Datei wurde geleert/rotiert
                    pos = 0
                if size > pos:
                    with EVENTS_FILE.open("r", encoding="utf-8") as fh:
                        fh.seek(pos)
                        chunk = fh.read()
                        pos = fh.tell()
                    for line in chunk.splitlines():
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            event = json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        event.setdefault("source", "script")
                        broadcast({"type": "event", "data": event})
        except OSError:
            pass
        time.sleep(1)


def watch_status() -> None:
    """Broadcastet regelmaessig eine Status-Momentaufnahme."""
    last = None
    while True:
        snap = container_status()
        payload = json.dumps(snap, ensure_ascii=False)
        if payload != last:
            broadcast({"type": "status", "data": snap})
            last = payload
        time.sleep(3)


def watch_docker_logs() -> None:
    """Streamt Logs der laufenden Ziele und meldet erkannte Angriffe."""
    client = docker_client()
    if client is None:
        return
    followed: dict = {}  # container-id -> thread

    def follow(container):
        service = container.labels.get("com.docker.compose.service", container.name)
        try:
            for raw in container.logs(stream=True, follow=True, since=int(time.time())):
                text = raw.decode("utf-8", "replace").strip()
                for pattern, attack_type, desc in LOG_PATTERNS:
                    if pattern.search(text):
                        broadcast({"type": "event", "data": {
                            "ts": now_iso(),
                            "tool": "log-parser",
                            "action": "observed",
                            "target": service,
                            "result": desc,
                            "attack_type": attack_type,
                            "status": "info",
                            "source": "observed",
                        }})
                        break
        except Exception:
            pass
        finally:
            followed.pop(container.id, None)

    while True:
        try:
            targets = client.containers.list(filters={
                "label": f"com.docker.compose.project={PROJECT}",
                "status": "running",
            })
        except Exception:
            targets = []
        for c in targets:
            service = c.labels.get("com.docker.compose.service", c.name)
            if service in ("kali", "dashboard"):
                continue
            if c.id not in followed:
                t = threading.Thread(target=follow, args=(c,), daemon=True)
                followed[c.id] = t
                t.start()
        time.sleep(5)


def start_background_threads() -> None:
    for fn in (watch_events_file, watch_status, watch_docker_logs):
        threading.Thread(target=fn, daemon=True).start()


# --- Routen --------------------------------------------------------------------

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/config")
def api_config():
    kb_path = APP_DIR / "kb_map.json"
    try:
        kb_map = json.loads(kb_path.read_text(encoding="utf-8"))
    except Exception:
        kb_map = {}
    return jsonify({
        "vault": OBSIDIAN_VAULT,
        "subdir": OBSIDIAN_SUBDIR,
        "kb_map": kb_map,
    })


@app.route("/api/status")
def api_status():
    return jsonify(container_status())


@app.route("/api/events")
def api_events():
    return jsonify(read_recent_events())


@app.route("/api/captures")
def api_captures():
    """Listet die pcap-Mitschnitte in data/captures/ (neueste zuerst)."""
    out = []
    try:
        files = sorted(CAPTURES_DIR.glob("*.pcap*"),
                       key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        files = []
    for p in files[:30]:
        try:
            st = p.stat()
        except OSError:
            continue
        out.append({
            "name": p.name,
            "size_kb": round(st.st_size / 1024, 1),
            "mtime": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(timespec="seconds"),
        })
    return jsonify(out)


@app.route("/captures/<path:name>")
def captures_download(name):
    # send_from_directory schuetzt vor Path-Traversal.
    return send_from_directory(CAPTURES_DIR, name, as_attachment=True)


@app.route("/stream")
def stream():
    def gen():
        q = queue.Queue(maxsize=200)
        with subscribers_lock:
            subscribers.add(q)
        # Initialer Snapshot, damit die Seite sofort gefuellt ist.
        yield f"data: {json.dumps({'type': 'status', 'data': container_status()})}\n\n"
        for ev in read_recent_events():
            ev.setdefault("source", "script")
            yield f"data: {json.dumps({'type': 'event', 'data': ev}, ensure_ascii=False)}\n\n"
        try:
            while True:
                try:
                    data = q.get(timeout=15)
                    yield f"data: {data}\n\n"
                except queue.Empty:
                    yield ": keepalive\n\n"
        finally:
            with subscribers_lock:
                subscribers.discard(q)

    return Response(gen(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


start_background_threads()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, threaded=True)
