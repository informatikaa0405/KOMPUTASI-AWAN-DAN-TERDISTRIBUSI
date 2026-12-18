# Tugas 7 (Pekan 7) — Konsistensi Data

## Analisis kasus FoodGo

Eventual consistency saja tidak cukup untuk seluruh operasi saldo e-wallet. Ketika top-up berhasil di Jakarta, pembacaan saldo lama di Bandung dapat membuat pesanan yang sebenarnya mampu dibayar ditolak. Untuk operasi debit, data usang lebih berbahaya lagi: dua wilayah dapat sama-sama melihat saldo tersedia lalu menerima pengeluaran yang totalnya melebihi saldo.

Untuk menjaga keputusan debit, gunakan satu jalur tulis otoritatif per akun (misalnya primary/leader) dengan pemeriksaan saldo dan pengurangan saldo secara atomik. Replika lain boleh diperbarui secara eventual untuk kebutuhan baca umum, tetapi transaksi debit harus menghubungi primary atau mekanisme quorum yang mencegah dua debit bersaing memakai nilai lama. Urutan global penulisan yang konsisten merupakan dasar yang lebih kuat daripada eventual consistency; jika sistem juga harus menghormati urutan waktu nyata antar transaksi, gunakan jaminan linearizable/serializable pada operasi saldo.

Read-Your-Writes (RYW) melengkapi jalur baca milik pelanggan. Setelah Jakarta menerima top-up, server mengembalikan token versi. Permintaan baca berikutnya membawa versi minimum itu. Jika Bandung belum mencapai versi tersebut, sistem mengarahkan baca ke Jakarta (atau menunggu replika mencapai versi minimum). Dengan begitu pelanggan melihat top-up miliknya segera, walaupun replika lain masih tertinggal. RYW menjamin pengalaman baca klien tersebut; RYW sendiri tidak mencegah overspending oleh transaksi lain.

### Skenario tanpa jaminan konsistensi

```mermaid
sequenceDiagram
    participant C as Pelanggan
    participant J as Server Jakarta
    participant B as Server Bandung
    participant R as Replikasi
    C->>J: Top-up Rp50.000
    J->>J: Saldo menjadi Rp50.000
    J-->>C: Top-up berhasil
    Note over J,B: Replikasi belum tiba; Bandung masih Rp0
    C->>B: Baca saldo untuk checkout
    B-->>C: Rp0 (data lama)
    C->>B: Pesan makanan
    B-->>C: Pembayaran ditolak (bug)
    R-->>B: Salin saldo Rp50.000 (terlambat)
```

### Skenario dengan primary untuk saldo dan Read-Your-Writes

```mermaid
sequenceDiagram
    participant C as Pelanggan
    participant J as Primary Jakarta
    participant B as Server Bandung
    participant R as Replikasi
    C->>J: Top-up Rp50.000
    J->>J: Simpan saldo dan versi 1
    J-->>C: Berhasil + token versi 1
    par Replikasi latar belakang
        J-->>R: Kirim saldo versi 1
        R-->>B: Terapkan versi 1 setelah delay
    and Baca segera setelah top-up
        C->>B: Baca saldo dengan minimum versi 1
        B->>B: Versi lokal 0 < 1
        B->>J: Alihkan baca ke primary
        J-->>B: Saldo Rp50.000, versi 1
        B-->>C: Saldo Rp50.000
    end
    C->>J: Bayar pesanan (debit atomik di primary)
    J->>J: Validasi saldo lalu kurangi sekali
    J-->>C: Hasil transaksi + versi baru
```

## Skenario tambahan: jumlah kursi acara yang tersisa

Untuk penghitung kursi acara yang hanya ditampilkan sebagai perkiraan, eventual consistency dapat diterima agar halaman tetap responsif saat lalu lintas tinggi. Angka di dua replika mungkin berbeda beberapa detik, tetapi reservasi final tetap harus divalidasi secara atomik pada primary agar kursi yang sama tidak dijual dua kali. Ini menunjukkan model konsistensi dapat berbeda untuk tampilan informasi dan keputusan transaksi.

## Simulasi

Program `src/replica_simulation.py` memperlihatkan pembacaan stale dari Bandung sebelum replikasi tiba, kemudian menunjukkan RYW mengalihkan baca ke Jakarta bila versi Bandung lebih rendah daripada token versi klien.

Jalankan dari folder ini:

```powershell
python src/replica_simulation.py
```

Hasil eksekusi yang diamati disimpan di `bukti/hasil-simulasi.txt`.

## Pembagian kontribusi kelompok

| Nama | NIM | Kontribusi |
|---|---|---|
| Mochammad Raditya Ramadani Akbar | 103072400039 | Menganalisis kasus dan model konsistensi data |
| Danendra Adi Wicaksono | 103072400076 | Mengerjakan simulasi (`src/replica_simulation.py`) |
| Rui Juniarta | 103072400090 | Mengumpulkan tugas |
| Arya Bariq Irawan | 103072400132 | Menyusun diagram dan dokumentasi |
