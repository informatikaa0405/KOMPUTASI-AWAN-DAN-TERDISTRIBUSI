# Jurnal Proses — Tugas 12

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Platform PaaS dipilih
- **Nama platform:** **PythonAnywhere** (*Beginner Free Tier*, \$0/bulan).
- **Alasan:** Gratis permanen tanpa memerlukan kartu kredit sama sekali, langsung mendukung aplikasi Python Flask melalui antarmuka WSGI dan manajemen file berbasis web.
- *(Catatan: Awalnya mencoba **Render**, namun saat akan melakukan deploy di dashboard Render muncul modal verifikasi **Add Card**, sehingga diputuskan beralih ke **PythonAnywhere** sesuai opsi tanpa kartu kredit yang dianjurkan pada panduan tugas.)*

## Kendala saat uji lokal & deploy
1. **Uji lokal (`ERR_CONNECTION_REFUSED` di `localhost:5000/health`):** Awalnya browser langsung dibuka sebelum server Flask menyala (dan sempat terkendala aktivasi virtual environment PowerShell). Diselesaikan dengan menjalankan `.\venv\Scripts\python.exe -m pip install -r requirements.txt` lalu `.\venv\Scripts\python.exe app.py` dan membiarkan terminal tetap berjalan saat mengakses `http://localhost:5000/` dan `http://localhost:5000/health`.
2. **Penyiapan repository & kebersihan folder `app/`:** Menghapus folder `app\venv` serta menambahkan `.gitignore` agar dependency lokal tidak ikut terunggah.
3. **Verifikasi email saat pendaftaran PythonAnywhere:** Sempat muncul error *"The user name or password is incorrect"* ketika membuka link verifikasi di perangkat seluler, diselesaikan dengan mengonfirmasi akun melalui sesi browser yang sudah login sebagai `nendrawicaksono`.
4. **Konfigurasi WSGI di PythonAnywhere:** Membuat folder `/home/nendrawicaksono/foodgo`, meng-upload `app.py` dan `requirements.txt`, membuat Web App Flask (`Python 3.13`), lalu mengarahkan `/var/www/nendrawicaksono_pythonanywhere_com_wsgi.py` ke `sys.path` `/home/nendrawicaksono/foodgo` dan mengimpor `from app import app as application` sebelum menekan tombol **Reload**.

## Link aplikasi aktif
- Halaman utama: https://nendrawicaksono.pythonanywhere.com/
- Health endpoint (JSON): https://nendrawicaksono.pythonanywhere.com/health

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 5 Des 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
