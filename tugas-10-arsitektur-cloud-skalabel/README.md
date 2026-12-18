# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Studi Kasus:** Situs web tiket konser **"TicketGo"** (*thundering herd*: lonjakan 1 juta pengguna dalam 1 menit saat penjualan tiket dibuka)  
**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

---

## Ringkasan Implementasi

Simulasi arsitektur skalabel dijalankan menggunakan **Docker Compose** dengan **Nginx** sebagai *reverse proxy / load balancer* (algoritma bawaan *round-robin*) di depan beberapa container aplikasi HTTP Python (`app/app.py`) yang identik dan *stateless*:

- **`app/app.py`:** Membaca `INSTANCE_ID` dari *environment variable*, mensimulasikan waktu proses `50 ms` (`time.sleep(0.05)`), dan mengembalikan respons `Ditangani oleh instance: <INSTANCE_ID>`.
- **`nginx/nginx.conf`:** Mendefinisikan blok `upstream app_backend` (`app1:8000`, `app2:8000`, `app3:8000`, lalu ditambah `app4:8000` pada skenario *scale-up*) dan meneruskan trafik port `80` melalui `proxy_pass http://app_backend;`.
- **`docker-compose.yml`:** Mengorkestrasi seluruh instance `app` dan `nginx` (port host `8080:80`).
- **`load_test.py`:** Mengirim **300 request** dengan **concurrency 30** menggunakan *semaphore* untuk membatasi thread aktif, serta mengukur distribusi per instance, *throughput* (`req/detik`), error, dan latensi (`min`, `avg`, `p50`, `p95`, `max`).

---

## 1. Bukti Distribusi Beban (Load Test Horizontal)

Pengujian dilakukan terhadap `http://localhost:8080/` dengan parameter identik (`TOTAL_REQUESTS = 300`, `CONCURRENCY = 30`).

### A. Skenario Horizontal 3 Instance (`app1`, `app2`, `app3`)
- Bukti terminal: [bukti/ps-horizontal-3.txt](bukti/ps-horizontal-3.txt), [bukti/loadtest-horizontal-3.txt](bukti/loadtest-horizontal-3.txt), [bukti/screenshot-horizontal-3.png](bukti/screenshot-horizontal-3.png)

| Metrik | Hasil Pengukuran |
|---|---|
| Total Request / Sukses / Error | 300 / 300 / 0 |
| Durasi Total | 0.76 detik |
| Throughput | 397.28 req/detik |
| Latensi (`min` / `avg` / `p50` / `p95` / `max`) | 53.8 ms / 67.3 ms / 63.0 ms / 105.2 ms / 146.6 ms |
| Distribusi `app1` | **100 request (33.3%)** |
| Distribusi `app2` | **100 request (33.3%)** |
| Distribusi `app3` | **100 request (33.3%)** |

### B. Skenario Scale-up Manual ke 4 Instance (`app1`, `app2`, `app3`, `app4`)
Setelah menambahkan service `app4` pada `docker-compose.yml` dan `server app4:8000;` pada `nginx/nginx.conf`, container dijalankan ulang dan diuji dengan parameter yang sama.
- Bukti terminal: [bukti/ps-horizontal-4.txt](bukti/ps-horizontal-4.txt), [bukti/loadtest-horizontal-4.txt](bukti/loadtest-horizontal-4.txt), [bukti/screenshot-horizontal-4.jpg](bukti/screenshot-horizontal-4.jpg)

| Metrik | Hasil Pengukuran | Perubahan vs 3 Instance |
|---|---|---|
| Total Request / Sukses / Error | 300 / 300 / 0 | Tetap 0% error |
| Durasi Total | 0.72 detik | Lebih cepat 0.04 detik (-5.3%) |
| Throughput | 414.35 req/detik | Naik +17.07 req/detik (+4.3%) |
| Latensi `avg` | 63.9 ms | Turun -3.4 ms (-5.1%) |
| Latensi `p95` | 81.4 ms | Turun -23.8 ms (**-22.6%**) |
| Latensi `max` | 100.1 ms | Turun -46.5 ms (**-31.7%**) |
| Distribusi `app1` | **75 request (25.0%)** | Beban per instance berkurang |
| Distribusi `app2` | **75 request (25.0%)** | Beban per instance berkurang |
| Distribusi `app3` | **75 request (25.0%)** | Beban per instance berkurang |
| Distribusi `app4` | **75 request (25.0%)** | Instance baru langsung menerima 1/4 beban |

**Kesimpulan Bukti Distribusi:** Nginx *round-robin* mendistribusikan beban secara merata sempurna (`100:100:100` pada 3 instance dan `75:75:75:75` pada 4 instance). Penambahan `app4` terbukti menurunkan *tail latency* secara signifikan (`p95` turun 22.6% dan `max` turun 31.7%) karena beban koneksi konkuren per instance berkurang dari 100 request menjadi 75 request.

---

## 2. Perbandingan Horizontal Scaling (3–4 Instance) vs Vertical Scaling (1 Instance Besar)

Untuk membandingkan secara langsung, dilakukan uji pembanding **Vertical Scaling** dengan menjalankan **1 container tunggal** (`app-vertical`) tanpa Nginx menggunakan batas resource lebih besar (`--cpus=2 --memory=1g`), lalu ditembak dengan `load_test.py` yang sama (`300 request`, `30 concurrency`).
- Bukti terminal: [bukti/ps-vertical-1.txt](bukti/ps-vertical-1.txt), [bukti/loadtest-vertical-1.txt](bukti/loadtest-vertical-1.txt), [bukti/screenshot-vertical-1.jpg](bukti/screenshot-vertical-1.jpg)

### Tabel Perbandingan Hasil Eksperimen

| Skenario | Jumlah Instance | Distribusi Beban | Durasi | Throughput | Avg / P95 / Max Latency | Error |
|---|---|---|---|---|---|---|
| **Horizontal (3 Instance + Nginx)** | 3 | `app1: 100`, `app2: 100`, `app3: 100` | 0.76 dtk | 397.28 req/dtk | 67.3 / 105.2 / 146.6 ms | 0 |
| **Horizontal (4 Instance + Nginx)** | 4 | `app1: 75`, `app2: 75`, `app3: 75`, `app4: 75` | 0.72 dtk | 414.35 req/dtk | 63.9 / 81.4 / 100.1 ms | 0 |
| **Vertical (1 Instance: 2 CPU, 1 GB)** | 1 | `app-vertical: 300 (100%)` | 0.67 dtk | 450.45 req/dtk | 60.4 / 78.5 / 95.1 ms | 0 |

### Analisis Berbasis Hasil Eksperimen

1. **Mengapa pada uji ringan 300 request/30 concurrency, 1 instance vertical terlihat sedikit lebih cepat (0.67 dtk vs 0.72 dtk)?**
   - Dalam simulasi `app.py`, pekerjaan per request adalah `time.sleep(0.05)` (operasi tunggu I/O ringan tanpa komputasi CPU berat), dan concurrency hanya 30 thread. Pada kondisi belum jenuh ini, 1 proses `ThreadingHTTPServer` dengan 2 CPU masih sanggup menangani 30 thread sekaligus.
   - Selain itu, skenario horizontal melewati **1 hop jaringan tambahan** melalui container `nginx` (`client → nginx → appX`), sedangkan skenario vertical langsung terhubung ke container aplikasi (`client → app-vertical`), sehingga terdapat selisih *proxy overhead* kecil sekitar ~3.5–7 ms pada latensi rata-rata.

2. **Mengapa untuk kasus *Thundering Herd* TicketGo (1 juta user/menit ≈ 16.667 req/detik), Horizontal Scaling jauh lebih tangguh?**
   - **Menghilangkan Single Point of Failure (SPOF):** Pada hasil uji vertical, **100% (300/300) request** menumpuk di satu container tunggal (`app-vertical`). Jika trafik melonjak menjadi ratusan ribu koneksi bersamaan hingga terjadi kehabisan file descriptor, OOM (*Out of Memory*), atau proses aplikasi *crash*, **seluruh situs TicketGo langsung lumpuh total**. Sebaliknya, pada Horizontal 4 instance, masing-masing instance hanya menerima **25% beban**; apabila satu instance tumbang, Nginx dapat mengalihkan trafik ke 3 instance lain yang masih sehat.
   - **Terbukti Menekan *Tail Latency* saat Skala Bertambah:** Ketika jumlah instance dinaikkan dari 3 ke 4, latensi ekstrem (`max`) anjlok dari **146.6 ms** menjadi **100.1 ms** dan `p95` turun dari **105.2 ms** ke **81.4 ms**. Pada aplikasi Python di dunia nyata yang juga memproses enkripsi TLS, validasi token, dan kueri CPU-bound, *Global Interpreter Lock (GIL)* membatasi satu proses Python untuk memanfaatkan banyak core secara paralel—menambah container horizontal menambah proses independen yang benar-benar paralel.
   - **Batas Keras (*Hardware Ceiling*):** Vertical scaling pada akhirnya mentok pada batas kapasitas fisik satu mesin (CPU/RAM maksimum server tunggal) dan sering membutuhkan *downtime/restart* saat upgrade resource. Horizontal scaling tidak memiliki batas mesin tunggal dan bisa menambah container baru secara *zero-downtime*.

---

## 3. Keterbatasan Simulasi Ini Dibanding *Auto-Scaling* Cloud Sungguhan

Pada simulasi Docker Compose ini, proses *scale-up* dari 3 ke 4 instance masih sepenuhnya **manual** (mengedit `docker-compose.yml` dan `nginx/nginx.conf`, lalu menjalankan `docker compose up --build -d --force-recreate`). Sebaliknya, pada sistem *auto-scaling* cloud nyata (seperti **AWS Auto Scaling Group**, **GCP Managed Instance Group**, atau **Kubernetes HPA**), kapasitas bertambah dan berkurang otomatis berdasarkan beban nyata.

Komponen-komponen yang dibutuhkan untuk mengubah simulasi manual ini menjadi *auto-scaling* otomatis:

1. **Metric Collector & Monitoring Agent** (mis. *Prometheus / CloudWatch Agent / cAdvisor*): mengumpulkan metrik *real-time* dari setiap container/node (penggunaan CPU, memori, jumlah koneksi aktif, *request per second*, dan latensi P95).
2. **Health Check & Readiness Probe**: mekanisme berkala pada Load Balancer untuk memastikan instance baru benar-benar siap menerima trafik sebelum dimasukkan ke pool *upstream*, dan otomatis mengeluarkan instance yang tidak responsif.
3. **Auto-Scaler / Policy Engine** (mis. *Kubernetes HPA / AWS ASG Scaling Policy*): mengevaluasi aturan ambang batas (*threshold*), misalnya *“jika rata-rata CPU > 70% atau latensi P95 > 200 ms selama 1 menit, tambah 2 replica; jika CPU < 25% selama 10 menit, kurangi replica”* beserta *cooldown period* agar tidak terjadi fluktuasi (*thrashing*).
4. **Service Discovery & Dynamic Upstream Reload**: agar Load Balancer otomatis mendaftarkan IP container baru (`app4`, `app5`, dst.) dan menghapus IP container yang dimatikan tanpa perlu mengedit `nginx.conf` atau me-restart proxy secara manual.
5. **Stateless Architecture & Externalized State** (mis. *Redis* untuk sesi/antrean tiket, database terpisah untuk transaksi): memastikan setiap instance tambahan identik dan tidak kehilangan data ketika *scale-in* (penghapusan instance saat trafik kembali normal).

---

## Struktur File Submission

```text
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── load_test.py
├── app/
│   ├── Dockerfile
│   └── app.py
├── nginx/
│   └── nginx.conf
└── bukti/
    ├── loadtest-horizontal-3.txt
    ├── loadtest-horizontal-4.txt
    ├── loadtest-vertical-1.txt
    ├── ps-horizontal-3.txt
    ├── ps-horizontal-4.txt
    ├── ps-vertical-1.txt
    ├── screenshot-horizontal-3.png
    ├── screenshot-horizontal-4.jpg
    └── screenshot-vertical-1.jpg
```
