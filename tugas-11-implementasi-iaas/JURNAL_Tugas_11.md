# Jurnal Proses — Tugas 11

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Pemilihan skenario otomasi
- **Skenario dipilih:** Kombinasi **Backup Otomatis Terjadwal (`rsync` + kompresi `tar.gz` + `cron`)** dan **Log Cleanup (> 7 hari)** untuk simulasi server internal perusahaan **"FoodGo Ops VM"**.
- **Alasan:** Kedua tugas ini adalah pekerjaan paling umum di server Linux kustom perusahaan (*internal ops server*), membutuhkan kontrol OS penuh (instalasi paket `cron` dan `rsync` melalui `apt`, konfigurasi `/etc/cron.d/`, serta manipulasi direktori `/var/log` dan `/data`), dan hasilnya dapat dibuktikan langsung melalui munculnya file arsip backup baru serta berkurangnya file log lama.

## Kendala saat build/run & langkah antisipasi
- **Base image OS penuh (`ubuntu:22.04`):** Menambahkan `ENV DEBIAN_FRONTEND=noninteractive` di `Dockerfile` agar proses `apt-get install` tidak terhenti menunggu input interaktif zona waktu (*tzdata*).
- **Kompatibilitas `cron` di dalam container Ubuntu:**
  1. Menambahkan `sed -i 's/\r$//' provision.sh` agar script tidak gagal dijalankan jika diedit pada host Windows (*CRLF* vs *LF*).
  2. Menyesuaikan konfigurasi `/etc/pam.d/cron` (`pam_loginuid.so` menjadi `optional`) dan menuliskan `SHELL=/bin/bash` serta `PATH` lengkap di `/etc/cron.d/foodgo-backup` agar job cron tetap bisa mengeksekusi `rsync`, `tar`, dan `find` dengan andal di dalam container.
  3. Menjaga container tetap hidup sambil mengalirkan log secara *real-time* (`tail -n +1 -f /opt/provision/provision.log`) serta memasang `trap` untuk `SIGINT`/`SIGTERM` agar container berhenti bersih saat dimatikan.

## Bukti otomasi berjalan
- **Build & Startup Container:** Image `foodgo-custom-vm` berhasil di-build dari `ubuntu:22.04` (`bukti/docker-build.txt`) dan container `foodgo-vm` (`45393f811b61`) berjalan menjalankan `./provision.sh` (`bukti/docker-ps.txt`).
- **Siklus `[INIT]` (`2026-12-06 11:19:12`–`11:19:13`):**
  - Menghapus 2 file log lama (`app-old-15d.log` dan `app-old-10d.log`), menyisakan `app-active.log` (50 bytes).
  - Membuat arsip backup pertama `foodgo-backup-20261206-111913.tar.gz` (310 bytes).
  - Menyalakan daemon `cron` (`PID: 59`).
- **Siklus `[CRON]` (`2026-12-06 11:20:01`):**
  - Daemon `cron` otomatis mengeksekusi `/opt/provision/run_maintenance.sh CRON` sesuai jadwal `* * * * *`.
  - Memverifikasi tidak ada lagi log `> 7 hari`, menyinkronkan data terbaru lewat `rsync`, dan menghasilkan arsip backup kedua `foodgo-backup-20261206-112001.tar.gz` (315 bytes).
- Bukti lengkap tersimpan di `bukti/provision-logs.txt`, `bukti/hasil-otomasi.txt`, dan `bukti/screenshot-otomasi-vm.jpg`.

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 4 Des 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
