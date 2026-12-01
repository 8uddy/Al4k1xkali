# Winziger Traffic-Sniffer: teilt die Netns eines Ziels (siehe docker-compose)
# und schreibt dessen kompletten Verkehr als pcap nach data/captures/.
FROM alpine:3.20

RUN apk add --no-cache tcpdump

COPY capture.sh /capture.sh
RUN chmod +x /capture.sh

CMD ["/capture.sh"]
