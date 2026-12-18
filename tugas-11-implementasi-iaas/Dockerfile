# Simulasi "VM Linux kustom" - pakai base image OS penuh (bukan slim/alpine)
# agar mendekati pengalaman provisioning VM IaaS sungguhan.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Install tools yang dibutuhkan untuk otomasi server internal perusahaan:
# - cron: penjadwalan tugas otomatis (backup & log cleanup)
# - rsync: sinkronisasi file backup secara inkremental
# - curl: verifikasi / health check HTTP
# - tar & gzip: pengarsipan & kompresi backup
# - procps: utilitas pemantauan proses (pgrep/ps)
RUN apt-get update && apt-get install -y \
    cron \
    rsync \
    curl \
    tar \
    gzip \
    procps \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && sed -i 's/^session\s\+required\s\+pam_loginuid.so/session optional pam_loginuid.so/' /etc/pam.d/cron || true

WORKDIR /opt/provision

COPY provision.sh .
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# Entrypoint menjalankan provision.sh saat container start
# (simulasi user-data script saat VM IaaS pertama kali menyala).
ENTRYPOINT ["./provision.sh"]
