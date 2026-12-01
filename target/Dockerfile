# Absichtlich simpel gehaltenes SSH-Ziel für das Lab.
FROM ubuntu:latest

RUN apt-get update && apt-get upgrade -y
RUN apt-get install -y net-tools nano iputils-ping openssh-server
RUN mkdir -p /var/run/sshd

# Root-Passwort beim Build setzen (siehe .env.example -> TARGET_ROOT_PASSWORD),
# niemals ein echtes Passwort fest hier eintragen.
ARG ROOT_PASSWORD=changeme123
RUN echo "root:${ROOT_PASSWORD}" | chpasswd
RUN sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

WORKDIR /root
EXPOSE 22
# -e: Logs (inkl. "Failed password") nach stderr -> von `docker logs` erfassbar,
# damit das Dashboard Angriffe aus den Ziel-Logs erkennen kann.
CMD ["/usr/sbin/sshd", "-D", "-e"]
