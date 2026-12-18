# Jurnal Proses — Tugas 7

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Diskusi pemilihan model konsistensi
- **Argumen yang dipertimbangkan:**
  1. **Eventual consistency saja:** Cukup untuk data yang boleh terlambat beberapa detik, tetapi tidak aman untuk saldo e-wallet FoodGo. Setelah top-up berhasil di Jakarta, Bandung masih bisa membaca saldo lama (Rp0) sehingga pesanan yang sebenarnya mampu dibayar ditolak. Pada operasi debit, dua wilayah bisa sama-sama melihat saldo tersedia lalu menerima pengeluaran yang totalnya melebihi saldo.
  2. **Satu jalur tulis otoritatif (primary/leader) per akun:** Pemeriksaan saldo dan pengurangan saldo dilakukan atomik di primary, sehingga dua debit yang bersaing tidak memakai nilai lama. Jika urutan waktu nyata antar transaksi juga harus dihormati, dibutuhkan jaminan linearizable/serializable.
  3. **Read-Your-Writes (RYW) untuk jalur baca pelanggan:** Setelah top-up, server mengembalikan token versi; pembacaan berikutnya membawa versi minimum itu. Jika Bandung belum mencapai versi tersebut, baca dialihkan ke Jakarta. RYW menjamin pelanggan melihat top-up miliknya sendiri, tetapi tidak mencegah overspending oleh transaksi lain.
- **Kesimpulan akhir & alasan:** Model dibedakan menurut jenis operasi. Debit saldo memakai primary dengan operasi atomik karena keputusan transaksi tidak boleh bergantung pada data usang. Pembacaan saldo oleh pelanggan memakai RYW agar top-up langsung terlihat walau replika lain masih tertinggal. Replika lain tetap diperbarui secara eventual untuk kebutuhan baca umum. Pembagian yang sama berlaku untuk penghitung kursi acara: tampilannya boleh eventual, tetapi reservasi final divalidasi atomik di primary agar kursi tidak terjual dua kali.

## Simulasi (jika dikerjakan)
- Simulasi dikerjakan di `src/replica_simulation.py` (replikasi Jakarta ke Bandung dengan delay 2 detik); hasil eksekusi tersimpan di `bukti/hasil-simulasi.txt`.
- **Skenario naif:** Top-up Rp50.000 ditulis di Jakarta (versi 1). Saat dibaca dari Bandung sebelum replikasi tiba, saldo yang terbaca masih **Rp0** (data lama). Setelah replikasi sampai, Bandung menampilkan **Rp50.000**.
- **Skenario Read-Your-Writes:** Top-up berikutnya membuat saldo Jakarta menjadi Rp70.000 (versi 2). Bandung masih di versi 1, sehingga baca **dialihkan ke Jakarta** dan pelanggan langsung melihat **Rp70.000** (versi minimum klien: 2), walau Bandung belum menerima replikasi.

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 27 Okt 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
