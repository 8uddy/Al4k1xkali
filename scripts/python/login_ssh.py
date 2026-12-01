#!/usr/bin/env python3
"""Einfacher SSH-Login gegen den 'target'-Container, optional mit anschließendem apt-Update.

Läuft innerhalb des kali-Containers, wo "target" per Docker-DNS auflösbar ist.

Nutzung (interaktiv):
    python3 login_ssh.py
"""
import argparse
import getpass

import paramiko

try:
    from lab_events import log_event
except Exception:  # Logging ist optional, darf das Skript nie brechen.
    def log_event(*args, **kwargs):
        return {}


def ssh_login(host: str, username: str, password: str = None,
              key_filename: str = None, run_update: bool = True) -> None:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        if key_filename:
            client.connect(hostname=host, username=username, key_filename=key_filename)
        elif password:
            client.connect(hostname=host, username=username, password=password)
        else:
            raise ValueError("Es muss entweder ein Passwort oder ein Key-Dateiname angegeben werden.")

        log_event("ssh", "login", target=host, result=f"Login ok als {username}",
                  status="success", attack_type="ssh-login")

        if run_update:
            _, stdout, _ = client.exec_command("sudo apt update && sudo apt upgrade -y")
            print(stdout.read().decode("utf-8"))
    except paramiko.AuthenticationException:
        log_event("ssh", "login", target=host, result=f"Auth fehlgeschlagen als {username}",
                  status="fail", attack_type="ssh-login")
        raise
    finally:
        client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="target", help="Ziel-Host (im Lab-Netz: target)")
    parser.add_argument("--username", default="root")
    parser.add_argument("--no-update", action="store_true",
                         help="kein apt update/upgrade nach dem Login ausführen")
    args = parser.parse_args()

    auth_method = input("Authentifizierung - 1) Benutzername/Passwort  2) Key: ").strip()

    if auth_method == "1":
        password = getpass.getpass("Passwort: ")
        ssh_login(args.host, args.username, password=password, run_update=not args.no_update)
    elif auth_method == "2":
        key_filename = input("Pfad zur SSH-Key-Datei: ").strip()
        ssh_login(args.host, args.username, key_filename=key_filename, run_update=not args.no_update)
    else:
        print("Ungültige Auswahl.")


if __name__ == "__main__":
    main()
