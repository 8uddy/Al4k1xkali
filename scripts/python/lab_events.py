#!/usr/bin/env python3
"""Schreibt strukturierte Angriffs-Events in einen gemeinsamen Log (data/events.jsonl).

Das Dashboard liest diese Datei und zeigt die Events live an. Jede Zeile ist ein
JSON-Objekt (JSON Lines). Nur fuer die eigene Lab-Umgebung.

Als Modul:
    from lab_events import log_event
    log_event("nmap", "scan", target="target", result="2 Ports offen", open_ports=[22, 80])

Als CLI (z.B. aus Bash-Skripten):
    python3 lab_events.py --tool nmap --action scan --target target --result "22,80 offen"
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def events_file() -> Path:
    """Pfad zur Event-Datei. Ueberschreibbar via LAB_EVENTS_FILE."""
    override = os.environ.get("LAB_EVENTS_FILE")
    if override:
        return Path(override)
    # scripts/python/lab_events.py -> parents[2] ist das Repo-/Container-Root (/root)
    root = Path(__file__).resolve().parents[2]
    return root / "data" / "events.jsonl"


def log_event(tool: str, action: str, target: str = None,
              result: str = None, **extra) -> dict:
    """Haengt ein Event an die Event-Datei an und gibt es zurueck."""
    event = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tool": tool,
        "action": action,
        "target": target,
        "result": result,
    }
    event.update({k: v for k, v in extra.items() if v is not None})

    path = events_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")
    except OSError as exc:
        # Logging darf ein Skript nie zum Absturz bringen.
        print(f"[lab_events] konnte Event nicht schreiben: {exc}")
    return event


def main() -> None:
    parser = argparse.ArgumentParser(description="Angriffs-Event in data/events.jsonl schreiben.")
    parser.add_argument("--tool", required=True, help="z.B. nmap, hydra, dvwa-bruteforce")
    parser.add_argument("--action", required=True, help="z.B. scan, login, bruteforce")
    parser.add_argument("--target", help="Zielhost/-service")
    parser.add_argument("--result", help="Kurzergebnis als Text")
    parser.add_argument("--status", choices=["start", "success", "fail", "info"],
                        help="optionaler Status")
    parser.add_argument("--hits", type=int, help="Anzahl Treffer (optional)")
    args = parser.parse_args()

    event = log_event(args.tool, args.action, target=args.target, result=args.result,
                      status=args.status, hits=args.hits)
    print(json.dumps(event, ensure_ascii=False))


if __name__ == "__main__":
    main()
