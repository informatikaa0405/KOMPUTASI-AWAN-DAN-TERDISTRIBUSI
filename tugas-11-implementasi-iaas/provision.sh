#!/bin/bash
# Tugas 11 - Script Otomasi Server Perusahaan ("FoodGo Ops VM")
# Skenario: Backup Otomatis Terjadwal (rsync + tar.gz + cron) & Log Cleanup (> 7 hari)

set -euo pipefail

LOG_FILE="/opt/provision/provision.log"
SOURCE_DIR="/data/foodgo-app"
BACKUP_SYNC_DIR="/data/backup/latest"
BACKUP_ARCHIVE_DIR="/data/backup/archives"
APP_LOG_DIR="/var/log/foodgo"
MAINTENANCE_SCRIPT="/opt/provision/run_maintenance.sh"
CRON_FILE="/etc/cron.d/foodgo-backup"

mkdir -p /opt/provision "$SOURCE_DIR" "$BACKUP_SYNC_DIR" "$BACKUP_ARCHIVE_DIR" "$APP_LOG_DIR"
: > "$LOG_FILE"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

log "=== Provisioning dimulai — simulasi VM IaaS baru menyala ==="
log "Host: $(hostname) | OS: $(grep PRETTY_NAME /etc/os-release | cut -d= -f2 | tr -d '"')"

# 1. Siapkan data aplikasi contoh & simulasi file log lama (> 7 hari) jika belum ada
if [ ! -f "$SOURCE_DIR/orders.csv" ]; then
    cat << 'EOF' > "$SOURCE_DIR/orders.csv"
order_id,customer,total_idr,status
FG-1001,Andi,85000,PAID
FG-1002,Budi,120000,PAID
EOF
    cat << 'EOF' > "$SOURCE_DIR/app-config.conf"
ENV=production
DB_HOST=10.0.1.15
RETENTION_DAYS=7
EOF
    log "Data aplikasi contoh dibuat di $SOURCE_DIR"
fi

if [ ! -f "$APP_LOG_DIR/app-active.log" ]; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') [INFO] Server transaksi aktif" > "$APP_LOG_DIR/app-active.log"
    echo "2026-01-01 01:00:00 [INFO] Log transaksi lama 1" > "$APP_LOG_DIR/app-old-10d.log"
    echo "2026-01-01 02:00:00 [INFO] Log transaksi lama 2" > "$APP_LOG_DIR/app-old-15d.log"
    touch -d "10 days ago" "$APP_LOG_DIR/app-old-10d.log"
    touch -d "15 days ago" "$APP_LOG_DIR/app-old-15d.log"
    log "Simulasi log aktif & log lama (>7 hari) disiapkan di $APP_LOG_DIR"
fi

# 2. Buat script pemeliharaan yang dipanggil saat init maupun oleh cron
cat << 'EOF' > "$MAINTENANCE_SCRIPT"
#!/bin/bash
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

MODE="${1:-CRON}"
SOURCE_DIR="/data/foodgo-app"
BACKUP_SYNC_DIR="/data/backup/latest"
BACKUP_ARCHIVE_DIR="/data/backup/archives"
APP_LOG_DIR="/var/log/foodgo"

ts() {
    date '+%Y-%m-%d %H:%M:%S'
}

echo "$(ts) - [$MODE] Memulai siklus backup & log cleanup..."

# A. Log cleanup: hapus log aplikasi lebih dari 7 hari
OLD_LOGS=$(find "$APP_LOG_DIR" -type f -name "*.log" -mtime +7)
if [ -n "$OLD_LOGS" ]; then
    DELETED_COUNT=$(echo "$OLD_LOGS" | wc -l)
    echo "$OLD_LOGS" | while read -r f; do
        rm -f "$f"
        echo "$(ts) - [$MODE] Log cleanup: menghapus log lama (>7 hari): $f"
    done
    echo "$(ts) - [$MODE] Total log lama dihapus: $DELETED_COUNT file"
else
    echo "$(ts) - [$MODE] Log cleanup: tidak ada log berumur >7 hari"
fi

# B. Simulasi pembaruan data kecil sebelum backup agar setiap snapshot unik
echo "FG-$(date +%H%M%S),AutoOrder,45000,PAID" >> "$SOURCE_DIR/orders.csv"

# C. Sinkronisasi inkremental dengan rsync + kompresi arsip tar.gz
rsync -a --delete "$SOURCE_DIR/" "$BACKUP_SYNC_DIR/"
ARCHIVE_NAME="foodgo-backup-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -czf "$BACKUP_ARCHIVE_DIR/$ARCHIVE_NAME" -C "$BACKUP_SYNC_DIR" .

ARCHIVE_SIZE=$(du -h "$BACKUP_ARCHIVE_DIR/$ARCHIVE_NAME" | cut -f1)
TOTAL_ARCHIVES=$(ls -1 "$BACKUP_ARCHIVE_DIR"/*.tar.gz 2>/dev/null | wc -l)
echo "$(ts) - [$MODE] Backup selesai: $BACKUP_ARCHIVE_DIR/$ARCHIVE_NAME ($ARCHIVE_SIZE) | Total arsip: $TOTAL_ARCHIVES"
EOF

chmod +x "$MAINTENANCE_SCRIPT"

# 3. Jalankan siklus pertama langsung saat provisioning (simulasi initial run)
"$MAINTENANCE_SCRIPT" "INIT" >> "$LOG_FILE" 2>&1

# 4. Daftarkan jadwal cron setiap 1 menit untuk demonstrasi
# (di lingkungan produksi dapat diubah ke '0 2 * * *' untuk backup harian pukul 02.00)
cat << EOF > "$CRON_FILE"
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
* * * * * root $MAINTENANCE_SCRIPT CRON >> $LOG_FILE 2>&1
EOF
chmod 0644 "$CRON_FILE"

service cron start >> "$LOG_FILE" 2>&1
if pgrep -x cron > /dev/null; then
    log "Daemon cron aktif (PID: $(pgrep -x cron | head -n1)) — jadwal '* * * * *' terdaftar di $CRON_FILE"
else
    log "PERINGATAN: daemon cron gagal berjalan!"
fi

log "Provisioning selesai. Memantau log otomasi (tunggu ~65 detik untuk melihat eksekusi [CRON] berikutnya)..."

# Tangkap sinyal stop agar container keluar bersih saat docker stop / Ctrl+C
TAIL_PID=""
cleanup() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - Menerima sinyal berhenti, mematikan cron..." >> "$LOG_FILE"
    service cron stop >/dev/null 2>&1 || true
    if [ -n "$TAIL_PID" ]; then
        kill "$TAIL_PID" 2>/dev/null || true
    fi
    exit 0
}
trap cleanup SIGINT SIGTERM

tail -n +1 -f "$LOG_FILE" &
TAIL_PID=$!
wait "$TAIL_PID"
