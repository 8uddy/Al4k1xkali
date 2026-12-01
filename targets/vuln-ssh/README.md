# targets/vuln-ssh/

Absichtlich verwundbares SSH/FTP-Ziel (Profil `sshftp`). **Nur Lab.**

- SSH (Port 22): schwache Logins `pentest:password123`, `root:toor`,
  Passwort-Login erlaubt → Brute-Force-/Enumeration-Übungen (z.B. `hydra`,
  `scripts/python/login_ssh.py`).
- FTP (Port 21): anonymer Lesezugriff, Flag unter `flag.txt`.

Aus dem kali-Container erreichbar als Host `vuln-ssh` (Docker-DNS). Kein
Host-Port-Mapping — bewusst nur intern angreifbar.

Starten: `./lab.sh up base sshftp`
