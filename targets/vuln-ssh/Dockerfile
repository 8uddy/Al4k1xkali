# Absichtlich verwundbares SSH/FTP-Ziel fuer das Lab (schwache Creds, anon FTP).
# NUR fuer die eigene, isolierte Lab-Umgebung.
FROM debian:stable-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server vsftpd \
 && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/run/sshd /var/run/vsftpd/empty

# --- schwache Zugangsdaten (nur Lab!) ---
RUN useradd -m -s /bin/bash pentest \
 && echo 'pentest:password123' | chpasswd \
 && echo 'root:toor' | chpasswd

# Passwort-Login + Root-Login erlauben (bewusst unsicher).
RUN sed -i 's/#\?PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config \
 && sed -i 's/#\?PasswordAuthentication.*/PasswordAuthentication yes/' /etc/ssh/sshd_config

# --- anonymer FTP mit lesbarer Flag ---
RUN mkdir -p /srv/ftp \
 && echo 'FLAG{lab-ftp-anonymous-access}' > /srv/ftp/flag.txt \
 && echo 'Willkommen auf dem (verwundbaren) Lab-FTP.' > /srv/ftp/README.txt \
 # root-owned & nicht beschreibbar: vsftpd laeuft sonst nicht im Chroot.
 && chown -R root:root /srv/ftp \
 && chmod 555 /srv/ftp && chmod 444 /srv/ftp/*

COPY vsftpd.conf /etc/vsftpd.conf
COPY start.sh /usr/local/bin/start.sh
RUN chmod +x /usr/local/bin/start.sh

EXPOSE 22 21
CMD ["/usr/local/bin/start.sh"]
