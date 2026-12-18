# Tugas 12 (Pekan 12) — Implementasi PaaS

**Studi Kasus:** Pengembang **FoodGo** ingin fokus menulis kode aplikasi Python (**Flask**) tanpa mengurus sistem operasi server, *patching* keamanan, konfigurasi *reverse proxy/web server*, maupun sertifikat HTTPS secara manual.  
**Materi terkait:** Platform as a Service (PaaS), Shared Responsibility Model.

---

## 1. Link Aplikasi Aktif & Bukti Deploy

- **Platform PaaS:** **PythonAnywhere** (*Beginner Free Tier*, \$0/bulan, tanpa kartu kredit)
- **URL Aplikasi Live:** https://nendrawicaksono.pythonanywhere.com/
- **URL Health Endpoint (JSON):** https://nendrawicaksono.pythonanywhere.com/health
- **Runtime Server Live:** Python `3.13.1` pada container host `blue-liveweb3`

### Bukti Screenshot (`bukti/`)

| Bukti | Keterangan | File |
|---|---|---|
| **Halaman Utama (`/`) Live** | Menampilkan kartu **FoodGo Web Service** (`LIVE ON PAAS`), Nama Kelompok, Waktu Server WIB/UTC, Host Container `blue-liveweb3`, dan Python `3.13.1` (`200 OK`) | [bukti/live-home.png](bukti/live-home.png) |
| **Endpoint `/health` Live** | Mengembalikan respons JSON `{"kelompok":"Kelompok FoodGo","python_version":"3.13.1","service":"foodgo-paas-app","status":"ok",...}` (`200 OK`) | [bukti/live-health.png](bukti/live-health.png) |
| **Dashboard PaaS** | Halaman konfigurasi Web App `nendrawicaksono.pythonanywhere.com` di dashboard PythonAnywhere dengan tombol Reload aktif | [bukti/dashboard-pythonanywhere.png](bukti/dashboard-pythonanywhere.png) |

*(Screenshot disematkan di bawah untuk pratinjau cepat:)*

![Halaman Utama Live di PythonAnywhere](bukti/live-home.png)

![Endpoint /health Live di PythonAnywhere](bukti/live-health.png)

![Dashboard PythonAnywhere](bukti/dashboard-pythonanywhere.png)

---

## 2. Tabel Perbandingan Tanggung Jawab (PaaS vs IaaS Tugas 11)

Mengacu pada **Shared Responsibility Model**, penggunaan PaaS (PythonAnywhere) memangkas sebagian besar pekerjaan infrastruktur yang sebelumnya wajib kita kelola sendiri pada simulasi IaaS (Tugas 11):

| Komponen / Lapisan Sistem | **Di IaaS (Tugas 11)** | **Di PaaS (Tugas 12 — PythonAnywhere)** | Siapa Bertanggung Jawab di PaaS? |
|---|---|---|---|
| **Perangkat Keras, Jaringan DC, Hypervisor** | Dikelola penyedia cloud | Dikelola penyedia cloud | **Platform (PythonAnywhere)** |
| **Sistem Operasi Linux & Security Patching** | Kita pilih & update manual (`FROM ubuntu:22.04`, `apt-get update && apt-get install`) | Sudah disediakan otomatis dan di-patch oleh PythonAnywhere tanpa akses `root` | **Platform (PythonAnywhere)** |
| **Web Server / Reverse Proxy & Port Binding** | Kita instal & konfigurasi manual (mis. Nginx/Apache, mapping port `8080:80`) | Sudah disediakan otomatis (`uWSGI`/Nginx internal); kita cukup mengarahkan file WSGI ke `from app import app as application` | **Platform (PythonAnywhere)** |
| **Sertifikat TLS/HTTPS & Subdomain Publik** | Harus beli domain, pasang Certbot/Let's Encrypt, dan atur perpanjangan manual | Otomatis aktif dengan HTTPS valid di subdomain `nendrawicaksono.pythonanywhere.com` | **Platform (PythonAnywhere)** |
| **Isolasi Proses, Runtime Python & Daemon** | Kita atur `ENTRYPOINT`, `service start`, dan jaga proses tetap hidup (`tail -f`) | Runtime `Python 3.13.1` dan siklus hidup *worker* dikelola penuh oleh platform via tombol **Reload** | **Platform (PythonAnywhere)** |
| **Kode Aplikasi, Logic Endpoint & Env Variable** | Dikelola pengembang | Dikelola pengembang (`app/app.py`, `requirements.txt`, `NAMA_KELOMPOK`, file WSGI) | **Pengguna / Kelompok** |
| **Keamanan Data & Validasi Input Aplikasi** | Dikelola pengembang | Tetap tanggung jawab pengembang (mis. `html.escape()` di `app.py` mencegah XSS) | **Pengguna / Kelompok** |

**Ringkasan hal yang tidak perlu kita urus sendiri di PaaS dibanding Tugas 11:**
1. Tidak perlu menulis `Dockerfile` atau memilih base OS Ubuntu dan menjalankan `apt-get`.
2. Tidak perlu mengonfigurasi firewall OS, port TCP (`80/443/8080`), atau *reverse proxy* Nginx secara manual.
3. Tidak perlu mengurus sertifikat SSL/TLS dan domain untuk mendapatkan akses `https://` publik.
4. Tidak perlu menulis script *startup daemon* atau menjaga proses server tetap hidup di background.

---

## 3. Kapan PaaS Tidak Cukup (Kebutuhan Library OS Khusus → Kembali ke IaaS / Kontainer Custom)

Kepraktisan PaaS dibayar dengan **berkurangnya kebebasan kontrol atas Sistem Operasi**. Pada platform PaaS seperti PythonAnywhere:
- Pengguna **tidak memiliki akses `root` (`sudo`)**, sehingga **tidak bisa menjalankan `apt-get install`** atau menginstal *package/driver* level OS.
- Pengguna juga **tidak bisa mengubah konfigurasi kernel**, menjalankan daemon latar belakang bebas seperti `cron` sistem atau `rsync` lintas mesin secara leluasa, atau mengontrol versi biner C/C++ level sistem.

### Skenario yang Memaksa Menggunakan IaaS / Kontainer Custom (Tugas 11) daripada PaaS:
1. **Kebutuhan Library OS atau Biner Sistem Khusus:** Misalnya aplikasi FoodGo membutuhkan `ffmpeg` dengan codec tertentu, `wkhtmltopdf`, `tesseract-ocr` bahasa khusus, Oracle Instant Client, atau library C/C++ yang tidak tersedia di daftar paket bawaan PaaS.
2. **Kebutuhan Driver Perangkat Keras / GPU (CUDA):** Layanan *machine learning* (mis. deteksi gambar makanan atau biometrik) memerlukan driver NVIDIA CUDA dan akses langsung ke GPU, yang tidak didukung oleh PaaS web standar.
3. **Daemon / Background System Services & Custom Network:** Jika aplikasi butuh menjalankan layanan seperti `cron` terjadwal, `rsync`, *message broker* lokal, atau port TCP/UDP non-HTTP (mis. gRPC/MQTT/WebSocket custom di port khusus), **IaaS atau Docker container custom (Tugas 11)** adalah pilihan yang tepat karena memberi kendali penuh atas OS dan seluruh proses di dalamnya.

---

## Struktur File Submission

```text
tugas-12-implementasi-paas/
├── README.md
├── JURNAL.md
├── .gitignore
├── app/
│   ├── app.py
│   └── requirements.txt
└── bukti/
    ├── dashboard-pythonanywhere.png
    ├── live-health.png
    └── live-home.png
```
