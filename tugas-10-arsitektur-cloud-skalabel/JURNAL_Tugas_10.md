# Jurnal Proses — Tugas 10

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Setup Nginx & multi-instance
- **Implementasi kode awal:** Mengisi `# TODO` pada `app/app.py` untuk membaca `INSTANCE_ID` dari *environment variable* dan mengirimkannya di HTTP response, lalu mengisi blok `upstream app_backend` dan `proxy_pass http://app_backend;` di `nginx/nginx.conf`.
- **Kendala yang ditemui saat menjalankan Docker:**
  1. Muncul peringatan `the attribute version is obsolete` dari `docker-compose.yml`, diselesaikan dengan menghapus baris `version: "3.8"`.
  2. Awalnya `docker compose up` gagal terhubung ke `//./pipe/dockerDesktopLinuxEngine` karena Docker Desktop belum berjalan. Setelah Docker Desktop dinyalakan hingga status *Engine running*, seluruh container (`app1`, `app2`, `app3`, dan `nginx`) berhasil *build* dan berjalan di port `8080`.
  3. Saat melakukan *scale-up* ke `app4`, perlu menambahkan flag `--force-recreate` pada `docker compose up --build -d --force-recreate` agar container `nginx` ikut memuat ulang file `nginx.conf` yang sudah diperbarui dengan `server app4:8000;`.

## Hasil Load Test Horizontal (3 instance)
- Parameter uji: `300 request`, `concurrency 30` ke `http://localhost:8080/`.
- **Distribusi request per instance:**
  - `app1`: 100 request (33.3%)
  - `app2`: 100 request (33.3%)
  - `app3`: 100 request (33.3%)
- **Performa:** Selesai dalam `0.76 detik` (`397.28 req/detik`), `0 error`, latensi `min=53.8 ms`, `avg=67.3 ms`, `p50=63.0 ms`, `p95=105.2 ms`, `max=146.6 ms`.
- Beban terdistribusi merata sempurna oleh mekanisme *round-robin* Nginx.

## Hasil Setelah Scale-up (4 instance)
- Menambahkan service `app4` (`INSTANCE_ID=app4`) di `docker-compose.yml` dan `server app4:8000;` di `nginx/nginx.conf`.
- **Distribusi request per instance:**
  - `app1`: 75 request (25.0%)
  - `app2`: 75 request (25.0%)
  - `app3`: 75 request (25.0%)
  - `app4`: 75 request (25.0%)
- **Performa:** Selesai dalam `0.72 detik` (`414.35 req/detik`), `0 error`, latensi `min=53.7 ms`, `avg=63.9 ms`, `p50=61.5 ms`, `p95=81.4 ms`, `max=100.1 ms`.
- Dibandingkan 3 instance, penambahan `app4` memangkas porsi beban tiap instance dari 33.3% menjadi 25.0% dan menurunkan latensi `p95` sebesar 22.6% serta latensi `max` sebesar 31.7%.

## Hasil Vertical Scaling (1 instance besar)
- Mematikan stack compose (`docker compose down`), lalu menjalankan 1 container tunggal `app-vertical` (`--cpus=2 --memory=1g`) langsung pada port `8080:8000` tanpa Nginx.
- **Distribusi:** `app-vertical`: 300 request (100.0%).
- **Performa:** Selesai dalam `0.67 detik` (`450.45 req/detik`), `0 error`, latensi `min=53.4 ms`, `avg=60.4 ms`, `p50=57.1 ms`, `p95=78.5 ms`, `max=95.1 ms`.
- **Catatan analisis:** Pada beban simulasi ringan (`time.sleep(0.05)` dengan 30 concurrency), 1 instance vertical sedikit lebih cepat karena belum jenuh dan tidak memiliki *hop* jaringan tambahan lewat Nginx. Namun seluruh 100% beban bertumpu pada satu container (*Single Point of Failure*), sehingga untuk skenario *thundering herd* nyata seperti TicketGo, arsitektur horizontal tetap jauh lebih aman dan tangguh.

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 3 Des 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
