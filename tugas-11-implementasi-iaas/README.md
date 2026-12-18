# Tugas 11 (Pekan 11) — Implementasi IaaS

**Studi Kasus:** Server Linux kustom perusahaan (**"FoodGo Ops VM"**) untuk menjalankan script otomasi internal (backup rutin & pembersihan log) dengan biaya minimal.  
**Materi terkait:** Infrastructure as a Service (IaaS), Shared Responsibility Model, Container vs Virtual Machine.

---

## Ringkasan Implementasi

Simulasi VM IaaS dibangun menggunakan base image OS Linux penuh (`ubuntu:22.04`) agar menyerupai lingkungan VM server konvensional:

- **`Dockerfile`:** Menggunakan `FROM ubuntu:22.04` (bukan `-slim`/`-alpine`), menginstal paket utilitas sistem (`cron`, `rsync`, `curl`, `tar`, `gzip`, `procps`, `ca-certificates`), menormalkan *line ending* `provision.sh`, lalu menetapkan `ENTRYPOINT ["./provision.sh"]` untuk mensimulasikan **user-data script** yang otomatis berjalan ketika VM IaaS pertama kali *booting*.
- **`provision.sh` (Skenario: Backup Otomatis Terjadwal & Log Cleanup > 7 Hari):**
  1. Menyiapkan data aplikasi contoh di `/data/foodgo-app/` dan log simulasi di `/var/log/foodgo/` (termasuk dua file log lama berumur 10 hari dan 15 hari).
  2. Membuat script `/opt/provision/run_maintenance.sh` yang menjalankan dua tugas pemeliharaan sekaligus:
     - **Log Cleanup:** Mencari dan menghapus log aplikasi berumur `> 7 hari` (`find ... -mtime +7`).
     - **Backup Terkompresi:** Menyinkronkan data aplikasi secara inkremental dengan `rsync -a --delete` ke `/data/backup/latest/`, lalu mengompresnya ke `/data/backup/archives/foodgo-backup-<TIMESTAMP>.tar.gz`.
  3. Menjalankan siklus awal (`[INIT]`) saat container menyala.
  4. Mendaftarkan jadwal cron `* * * * *` di `/etc/cron.d/foodgo-backup` dan menyalakan daemon `cron` (jadwal 1 menit dipakai untuk demonstrasi; pada server produksi dapat diubah ke `0 2 * * *` untuk backup harian pukul 02.00).

### Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

*(Tunggu ~65 detik setelah container berjalan untuk mengamati eksekusi `[CRON]` otomatis pertama pada log di terminal.)*

---

## Bukti Otomasi Berjalan Nyata

Seluruh bukti hasil build dan eksekusi tersimpan di folder `bukti/`:
- Log build image: [bukti/docker-build.txt](bukti/docker-build.txt)
- Status container berjalan: [bukti/docker-ps.txt](bukti/docker-ps.txt)
- Log lengkap provisioning & eksekusi cron: [bukti/provision-logs.txt](bukti/provision-logs.txt)
- Verifikasi isi direktori arsip backup, log, dan crontab: [bukti/hasil-otomasi.txt](bukti/hasil-otomasi.txt)
- Screenshot eksekusi terminal: [bukti/screenshot-otomasi-vm.jpg](bukti/screenshot-otomasi-vm.jpg)

### Ringkasan Hasil Pengamatan (`bukti/provision-logs.txt` & `bukti/hasil-otomasi.txt`)

| Tahap | Waktu (UTC) | Aktivitas yang Terbukti Berjalan | Hasil Konkret |
|---|---|---|---|
| **Build Image** | — | `docker build -t foodgo-custom-vm .` | Selesai sukses (`#10 DONE 1.4s`) berbasis `ubuntu:22.04` |
| **Boot & `[INIT]`** | `11:19:12` – `11:19:13` | `provision.sh` jalan otomatis saat container `45393f811b61` (`Ubuntu 22.04.5 LTS`) menyala | Menghapus **2 file log lama** (`app-old-15d.log`, `app-old-10d.log`); menyisakan `app-active.log` (50 B); membuat arsip pertama `foodgo-backup-20261206-111913.tar.gz` (**310 bytes**) |
| **Daemon `cron`** | `11:19:13` | `service cron start` | Daemon `cron` aktif (`PID: 59`), job terdaftar di `/etc/cron.d/foodgo-backup` |
| **Eksekusi `[CRON]`** | `11:20:01` | Daemon `cron` memicu `run_maintenance.sh CRON` secara otomatis | Tidak ada log `>7 hari` tersisa; menyinkronkan data terbaru dan membuat arsip kedua `foodgo-backup-20261206-112001.tar.gz` (**315 bytes**), total arsip bertambah menjadi **2 file** |

---

## Analisis Wajib

### 1. Mengapa Skenario Ini Termasuk IaaS (Bukan PaaS atau SaaS)?

Dalam model layanan cloud **NIST** dan **Shared Responsibility Model**, pembeda utama IaaS dibanding PaaS dan SaaS adalah **tingkat kendali atas Sistem Operasi (OS) dan lapisan di atasnya**:

| Lapisan Sistem | **IaaS** (Skenario Ini) | **PaaS** (mis. Heroku / App Engine) | **SaaS** (mis. Google Workspace) |
|---|---|---|---|
| Perangkat keras fisik, jaringan DC, *hypervisor* | Dikelola Penyedia Cloud | Dikelola Penyedia Cloud | Dikelola Penyedia Cloud |
| **Sistem Operasi (OS Linux)** & *patching* | **Dikelola Pengguna** (`ubuntu:22.04`) | Dikelola Penyedia Cloud | Dikelola Penyedia Cloud |
| **Paket utilitas, daemon (`cron`), & *runtime*** | **Dikelola Pengguna** (`apt install cron rsync`) | Dikelola Penyedia Cloud | Dikelola Penyedia Cloud |
| **Script otomasi, jadwal, konfigurasi & data** | **Dikelola Pengguna** (`provision.sh`, `/data/`) | Dikelola Pengguna (hanya kode app) | Hanya data pengguna |

Skenario perusahaan ini **wajib menggunakan IaaS** karena kebutuhan utamanya adalah **server Linux kustom** dengan kontrol penuh sampai level OS: menginstal paket sistem via `apt`, menulis *shell script* sistem (`provision.sh`), memodifikasi direktori `/etc/cron.d/` dan `/var/log/`, serta menjalankan daemon sistem (`cron`). Pada **PaaS**, pengembang tidak diberi akses root ke OS maupun kebebasan mengelola daemon sistem seperti `cron` dan `rsync` lintas direktori OS; sementara pada **SaaS**, pengguna hanya memakai aplikasi jadi tanpa akses infrastruktur sama sekali.

---

### 2. Perbedaan Docker Container vs VM Sungguhan & Keterbatasan Simulasi Ini

Meskipun container Docker di sini digunakan untuk mensimulasikan VM IaaS, secara arsitektur keduanya memiliki perbedaan mendasar:

| Aspek | **Docker Container (Simulasi Tugas Ini)** | **VM Sungguhan (AWS EC2 / VirtualBox)** |
|---|---|---|
| **Mekanisme Isolasi** | Isolasi level proses menggunakan fitur kernel Linux (*namespaces* & *cgroups*). **Berbagi satu kernel** yang sama dengan OS host (pada Windows, berbagi kernel Linux milik WSL 2 / Docker Desktop VM). | Isolasi level perangkat keras melalui **Hypervisor** (KVM, Nitro, Xen, VirtualBox). Setiap VM memiliki **kernel OS sendiri** yang terpisah penuh. |
| **Overhead & Waktu Boot** | Sangat ringan (ukuran puluhan–ratusan MB); waktu boot hitungan **detik** karena tidak perlu booting kernel/BIOS/systemd penuh. | Lebih berat (ukuran image GB); waktu boot lebih lama (**puluhan detik–menit**) karena menjalankan proses boot OS lengkap beserta kernelnya. |
| **Keamanan & *Blast Radius*** | Batas isolasi lebih tipis; kerentanan pada kernel host berpotensi memengaruhi semua container di host yang sama. | Isolasi kuat (*hardware-assisted virtualization*); kompromi pada guest OS tetap terkurung di dalam VM tersebut. |
| **Use Case Paling Cocok** | *Microservices*, aplikasi *stateless*, CI/CD, lingkungan dev/test yang portabel dan cepat di-scale. | Beban kerja *multi-tenant* dengan kebutuhan isolasi ketat, aplikasi *legacy* monolitik, sistem yang butuh konfigurasi kernel/OS khusus. |

#### Kapan Simulasi Docker Ini **Tidak Cukup** Merepresentasikan IaaS Asli?
1. **Kebutuhan Kernel Kustom atau Modul Kernel (`modprobe` / `sysctl` tingkat lanjut):** Karena container berbagi kernel host, perusahaan tidak bisa mengganti versi kernel, memuat modul kernel khusus (mis. driver *filesystem* ZFS/NFS tertentu, modul *iptables/eBPF* khusus), atau mengatur parameter kernel terpisah per mesin.
2. **Kebutuhan OS Non-Linux di Host Linux (atau Sebaliknya):** Container Linux tidak dapat menjalankan VM Windows Server asli pada host Linux—sedangkan IaaS sejati (EC2/Azure VM) bisa menjalankan Linux, Windows, maupun BSD berdampingan di atas hypervisor yang sama.
3. **Manajemen `systemd` & Layanan Sistem Penuh:** Container Docker umumnya menjalankan 1 proses utama (sehingga di tugas ini `service cron start` dijalankan manual dalam `provision.sh`), sedangkan VM IaaS asli memakai `systemd` sebagai PID 1 yang mengelola banyak *service unit*, *journald*, SSH (`sshd`), firewall `ufw`, dan *mounting* disk EBS secara alami.
4. **Penyimpanan Persisten & Jaringan Virtual (VPC/Security Group):** Di Docker tanpa volume eksternal, isi `/data/backup` ikut hilang jika container dihapus (`--rm`). Pada IaaS nyata, volume disk (**EBS**) persisten terpisah dari siklus hidup instance, dan aturan firewall diatur di level hypervisor/jaringan (*Security Group* & *VPC*).

---

### 3. Estimasi Kasar Biaya Jika Di-Deploy ke VM Cloud Nyata (AWS EC2)

Untuk menjalankan skenario otomasi ringan perusahaan (`cron`, `rsync`, arsip log dan backup kecil) dengan **biaya minimal**, spesifikasi VM cloud yang memadai adalah instance kelas *burstable* terkecil:

- **Rekomendasi Instance:** **AWS EC2 `t2.micro`** (1 vCPU, 1 GiB RAM) atau generasi lebih baru **`t3.micro`** (2 vCPU *burstable*, 1 GiB RAM) dengan OS **Ubuntu Server 22.04 LTS**, ditambah penyimpanan **EBS `gp3` 30 GB** (untuk OS + ruang arsip backup lokal sementara sebelum dipindah ke *object storage* S3).
- **Status Free Tier:** Memenuhi syarat **AWS Free Tier** (750 jam/bulan untuk `t2.micro`/`t3.micro` + 30 GB EBS selama 12 bulan pertama bagi akun yang memenuhi syarat → **USD 0/bulan**).
- **Estimasi Biaya Setelah Keluar dari Free Tier (On-Demand 24/7, region Asia Pasifik seperti Singapura/Jakarta):**
  - **Komputasi EC2 (`t2.micro` / `t3.micro`):** sekitar **\$0.0116 – \$0.014 per jam** × 730 jam/bulan ≈ **\$8.50 – \$10.20 / bulan**. *(Catatan: jika server otomasi ini hanya perlu menyala terjadwal mis. 2 jam/hari untuk backup lalu dimatikan otomatis, biaya komputasi turun menjadi di bawah \$1/bulan).*
  - **Storage EBS (`gp3` 30 GB):** sekitar **\$0.08 – \$0.096 / GB-bulan** × 30 GB ≈ **\$2.40 – \$2.90 / bulan**.
  - **Total Estimasi Kasar (menyala penuh 24/7):** sekitar **\$11 – \$13 / bulan** (kisaran **Rp175.000 – Rp210.000 / bulan** dengan asumsi kurs Rp16.000/USD), belum termasuk biaya *data transfer out* apabila mengirim backup keluar region AWS.

---

## Struktur File Submission

```text
tugas-11-implementasi-iaas/
├── README.md
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/
    ├── docker-build.txt
    ├── docker-ps.txt
    ├── hasil-otomasi.txt
    ├── provision-logs.txt
    └── screenshot-otomasi-vm.jpg
```
