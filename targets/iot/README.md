# targets/iot/

Simuliertes IoT-Gerät („SmartHome Cam X1") für das Lab (Profil `iot`). **Nur Lab.**

Absichtliche Schwachstellen zum Üben:
- **Web-Admin** (Port 80 → Host `http://localhost:8081`): Default-Login
  `admin` / `admin`; das Diagnose-„Ping"-Tool ist für **Command Injection**
  anfällig (z.B. `host=8.8.8.8; cat /etc/passwd`).
- **Telnet** (Port 23): Login `admin` / `admin`.

Aus dem kali-Container erreichbar als Host `iot`.

Starten: `./lab.sh up base iot`
