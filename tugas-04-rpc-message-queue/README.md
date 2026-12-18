# Tugas 4 (Pekan 4) — Komunikasi Antar Komponen

Implementasi simulasi komunikasi FoodGo mencakup RPC sinkron untuk pertanyaan saldo dan RabbitMQ untuk notifikasi pembayaran secara asinkron.

## Jalur A — RPC

Server `rpc/server.py` menyimpan saldo contoh dalam memori dan menyediakan `cek_saldo(user_id)` serta `proses_pembayaran(user_id, jumlah)` melalui XML-RPC. Akun yang tidak dikenal menghasilkan saldo nol; pembayaran ditolak jika akun tidak dikenal, jumlah tidak positif, atau saldo kurang. Server hanya mengikat ke loopback lokal pada port 8000.

Jalankan dari folder ini di dua terminal:

```powershell
python rpc/server.py
python rpc/client.py
```

Client menunggu balasan untuk setiap pemanggilan. Waktu `cek_saldo` ditampilkan agar sifat request-response sinkron terlihat. Jika server mati sebelum menjawab, client tidak memperoleh hasil sukses dan menerima kegagalan koneksi atau fault; aplikasi produksi perlu timeout, retry yang aman, dan penanganan kegagalan.

## Jalur B — RabbitMQ

`mq/publisher.py` mengirim tiga event JSON ke antrean durable `pembayaran_berhasil`, dengan pesan persisten dan konfirmasi dari broker. Publisher tidak menunggu balasan consumer. `mq/consumer.py` mengakui pesan setelah pemrosesan (`basic_ack`); pesan yang belum diakui dapat dikirim ulang broker. Saat consumer berhenti, pesan yang diterima broker tetap mengantre sampai consumer tersambung kembali. Antrean durable dan pesan persisten juga membantu pesan bertahan dari restart broker.

Jalankan Docker Desktop terlebih dahulu, lalu dari folder `mq`:

```powershell
docker compose up -d
python -m pip install -r requirements.txt
# Terminal 1
python consumer.py
# Terminal 2
python publisher.py
```

Untuk uji decoupling, hentikan consumer dengan Ctrl+C, jalankan publisher beberapa kali, lalu nyalakan consumer lagi. Catat jumlah pesan yang diterima dan simpan tangkapan layar terminal serta dashboard `http://localhost:15672` ke folder `bukti/`. Jangan menganggap pesan tersimpan sebelum broker menerima publish; hasil percobaan harus dicatat berdasarkan yang benar-benar terlihat.

## Analisis pemilihan pola

RPC cocok untuk `cek_saldo` karena modul Pesanan membutuhkan jawaban langsung sebelum menentukan langkah berikutnya. RPC juga sesuai untuk meminta hasil proses pembayaran bila alur pengguna harus segera mengetahui sukses atau gagal. Sifat sinkron membuat pemanggil bergantung pada ketersediaan server dan jaringan; jika server lambat atau mati, pemanggil tertahan atau gagal.

Message queue cocok untuk notifikasi pembayaran ke Kurir karena pembayaran tidak perlu menunggu modul Kurir. Broker menyimpan event ketika consumer sedang sibuk atau offline, lalu consumer memprosesnya setelah tersedia. Konsekuensinya, notifikasi dapat terlambat dan pesan dapat diproses ulang, sehingga consumer idealnya idempoten. Menggunakan RPC untuk notifikasi membuat modul pembayaran ikut menunggu Kurir; menggunakan antrean untuk pertanyaan saldo tidak memberi jawaban seketika tanpa pola balasan tambahan.

## Hasil pemeriksaan

RPC sudah dijalankan lokal: `cek_saldo("user1")` memberi Rp50.000, pembayaran Rp20.000 berhasil, dan saldo menjadi Rp30.000. Catatan hasilnya ada di `bukti/hasil-uji-rpc.txt`. Syntax Python untuk kedua jalur juga berhasil diperiksa. Uji RabbitMQ belum dijalankan karena Docker tidak tersedia di lingkungan ini. Jalankan langkah Jalur B di atas dan simpan tangkapan layar setelah RabbitMQ tersedia; jangan mengisi hasil uji sebelum benar-benar mengamatinya.

