# Kali-Angreifer-Container für das Lab.
FROM kalilinux/kali-rolling:latest

RUN apt-get update && apt-get upgrade -y

# Pentest-Tools + Python für die mitgelieferten Skripte (scripts/) + OpenVPN für HTB
RUN apt-get install -y \
    net-tools nano iputils-ping \
    nmap metasploit-framework hydra \
    tcpdump \
    openvpn \
    python3 python3-pip

COPY scripts/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --break-system-packages -r /tmp/requirements.txt

WORKDIR /root

CMD ["/bin/bash"]
