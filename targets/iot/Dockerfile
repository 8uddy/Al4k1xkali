# Simuliertes IoT-Geraet fuer das Lab: Web-Admin (Default-Creds, Command Injection)
# + Telnet mit schwachen Creds. NUR fuer die eigene, isolierte Lab-Umgebung.
FROM alpine:3.20

# python3 fuer den Web-Admin, busybox-extras fuer telnetd/login.
RUN apk add --no-cache python3 busybox-extras

# Schwache Telnet-/Shell-Creds (nur Lab!): admin/admin.
RUN adduser -D admin && echo 'admin:admin' | chpasswd

COPY device.py /opt/device.py
COPY start.sh /usr/local/bin/start.sh
RUN chmod +x /usr/local/bin/start.sh

EXPOSE 80 23
CMD ["/usr/local/bin/start.sh"]
