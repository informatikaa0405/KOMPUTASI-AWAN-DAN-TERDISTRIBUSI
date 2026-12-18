# Jurnal Proses — Tugas 4

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Jalur yang dipilih
- **Keduanya (Jalur A RPC dan Jalur B Message Queue)**, dengan pembagian sesuai sifat komunikasinya:
  - **RPC (XML-RPC)** untuk `cek_saldo` dan `proses_pembayaran`, karena modul Pesanan membutuhkan jawaban langsung (sinkron) sebelum menentukan langkah berikutnya.
  - **Message Queue (RabbitMQ)** untuk notifikasi pembayaran ke Kurir, karena pembayaran tidak perlu menunggu modul Kurir. Jika Kurir sedang sibuk atau mati, event tetap tersimpan di antrean `pembayaran_berhasil` dan diproses setelah consumer tersambung kembali.

## Kendala teknis
- **Jalur A (RPC):** server (`rpc/server.py`, port 8000) dan client (`rpc/client.py`) berjalan lokal tanpa error; hasilnya tercatat di `bukti/hasil-uji-rpc.txt` (exit code client 0).
- **Jalur B (RabbitMQ):** **[ISI SENDIRI: error/kendala yang benar-benar muncul saat `docker compose up -d`, instalasi `pika`, atau menjalankan `consumer.py` dan `publisher.py`, beserta cara mengatasinya. Tulis "tidak ada kendala" jika memang tidak ada.]**

## Uji "pesan tidak hilang" (khusus Jalur B)
- Langkah uji: matikan consumer → jalankan publisher → nyalakan consumer
- Hasil yang diamati: **[ISI SENDIRI setelah uji dijalankan: jumlah pesan yang terkirim publisher, jumlah pesan yang menumpuk di antrean saat consumer mati (lihat dashboard `http://localhost:15672`), dan jumlah pesan yang diterima consumer setelah dinyalakan kembali. Simpan tangkapan layar terminal dan dashboard di `bukti/`.]**

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 6 Okt 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
