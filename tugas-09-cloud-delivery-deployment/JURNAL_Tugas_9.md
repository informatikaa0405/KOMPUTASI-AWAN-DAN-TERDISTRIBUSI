# Jurnal Proses — Tugas 9

**Kelompok:** Mochammad Raditya, Danendra Adi, Arya Bariq, Rui Juniarta

## Diskusi deployment model
- **Opsi yang dipertimbangkan:**
  1. **Public Cloud Murni:** Sempat dipertimbangkan karena unggul di *rapid elasticity* untuk menangani lonjakan trafik Pemilu dan PPDB serta mudah dijangkau ribuan instansi (*broad network access*). Namun langsung gugur karena melanggar syarat mutlak studi kasus: data kependudukan (NIK dan biometrik yang diatur UU PDP) tidak boleh disimpan di infrastruktur yang tidak dikendalikan penuh oleh negara.
  2. **Private Cloud Murni:** Sangat kuat dari sisi kedaulatan data, isolasi *resource pooling*, dan kontrol keamanan negara. Namun saat didiskusikan lebih lanjut, Private Cloud murni lemah di karakteristik *rapid elasticity* — untuk mengantisipasi lonjakan akses 10x–50x saat musim Pemilu atau PPDB, negara harus melakukan *over-provisioning* perangkat keras fisik yang sebagian besar waktu akan menganggur (*underutilized*), dan tetap berisiko *downtime* jika lonjakan melebihi batas fisik server.
  3. **Community Cloud (Pemerintahan):** Menarik karena secara organisasi sistem ini memang dipakai lintas instansi pemerintahan (Dukcapil daerah, Kepolisian). Namun karena pengguna sistem juga mencakup sektor swasta (bank untuk KYC) dan masyarakat luas dengan lonjakan trafik ekstrem, Community Cloud murni masih memiliki keterbatasan kapasitas fisik yang mirip dengan Private Cloud.
  4. **Hybrid Cloud (Pilihan Final):** Dipilih sebagai solusi paling seimbang untuk menyelesaikan konflik antara **kerahasiaan/kendali penuh negara** vs **skalabilitas elastis**. Segmen inti (*Government Private Cloud*) menyimpan dan memproses seluruh data PII/biometrik di bawah kendali penuh negara, sedangkan segmen *Public Cloud* dimanfaatkan secara ketat hanya sebagai lapisan *edge/stateless* (WAF, CDN, portal informasi, dan antrean) dengan aturan *Zero-PII-at-Rest*.

## Diskusi service model per komponen
- **Pemisahan komponen berdasarkan sensitivitas data & kebutuhan kontrol:**
  - **Database Inti Kependudukan & Vault Biometrik → IaaS (Private Cloud):** Disepakati wajib menggunakan IaaS di infrastruktur negara agar tim keamanan pemerintah memiliki kendali penuh hingga level sistem operasi, enkripsi penyimpanan berbasis HSM, dan segmentasi jaringan tanpa ketergantungan pada pihak ketiga.
  - **Engine Pencocokan Biometrik (ABIS) & Kriptografi → IaaS (Private Cloud):** Memerlukan akselerasi perangkat keras khusus (CPU/GPU) dan isolasi memori ketat sehingga IaaS paling sesuai.
  - **API Gateway Internal & Layanan Verifikasi KYC → PaaS (Private PaaS / Kubernetes Internal):** Awalnya dipertimbangkan menggunakan IaaS juga, tetapi akhirnya dipilih Private PaaS agar tim pengembang lebih cepat merilis pembaruan layanan, menerapkan *rate limiting*, dan melakukan *auto-scaling* pod verifikasi (*blind matching*) tanpa dibebani pemeliharaan OS harian.
  - **Portal Publik & Lapisan Edge (Cek Status, PPDB/Pemilu Info, WAF/CDN) → PaaS (Public Cloud, Zero-PII):** Dipilih PaaS di Public Cloud karena sifat trafiknya sangat fluktuatif dan membutuhkan *rapid elasticity* instan untuk melindungi Private Cloud dari lonjakan langsung maupun serangan DDoS.
  - **Layanan Helpdesk / Ticketing Instansi → SaaS (Non-PII):** Dipilih SaaS hanya untuk kebutuhan operasional pendukung ribuan operator Dukcapil/bank agar tidak membuang sumber daya membangun sistem *ticketing* dari nol, dengan kebijakan ketat larangan mencantumkan data NIK/biometrik di dalam tiket.

## Catatan Risiko & Verifikasi Akhir
- Diskusi mengerucut pada titik paling krusial dari Hybrid Cloud, yaitu **batas integrasi Private–Public**: memastikan tidak ada kebocoran data akibat *caching/logging* di Public Cloud, mencegah *bottleneck* pada jalur *interconnect* saat Pemilu/PPDB, serta mencegah penyalahgunaan akses oleh ribuan instansi mitra melalui *Zero Trust* (mTLS) dan *anomaly detection* berbasis *measured service*.
- Diagram arsitektur pendukung disusun di `bukti/arsitektur-hybrid-kependudukan.svg` untuk memperjelas pemisahan zona *Public (Zero-PII)* dan *Private (Full State Control)*.

## Log Penggunaan AI (Level 2)

> Penggunaan AI dibatasi untuk membantu memahami materi dan mencari ide, bukan untuk membuat kode atau menghasilkan teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 25 Nov 2026 | ChatGPT | Meminta penjelasan agar tidak bingung memahami materi dan meminta ide untuk tugas. | ChatGPT membantu menjelaskan konsep dan alur agar lebih mudah dipahami serta memberikan ide awal sebagai bahan pertimbangan. | Penjelasan dan ide digunakan sebagai referensi untuk memahami materi. Kelompok menentukan pilihan dan menyusun isi jurnal dengan kata-kata sendiri serta menyesuaikannya dengan hasil diskusi dan diagram kelompok. |
