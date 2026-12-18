# Tugas 9 (Pekan 9) — Cloud Delivery & Deployment Model

**Studi Kasus:** Sistem Data Kependudukan Nasional (Nama, NIK, Alamat, Data Biometrik)  
**Referensi Standar:** NIST SP 800-145 (*The NIST Definition of Cloud Computing*) & UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)

---

## Ringkasan Eksekutif

Untuk memenuhi kebutuhan **kerahasiaan tinggi dan kedaulatan data negara** sekaligus **skalabilitas elastis** saat lonjakan trafik musiman (Pemilu, PPDB/pendaftaran sekolah, dan verifikasi KYC massal oleh ribuan instansi), arsitektur yang paling tepat adalah:

- **Deployment Model:** **Hybrid Cloud** (kombinasi **Government Private Cloud** yang dikendalikan penuh oleh negara sebagai segmen inti data kependudukan, dipadukan dengan **Public Cloud** secara terbatas pada lapisan *edge/stateless* tanpa penyimpanan data pribadi/PII).
- **Service Model:** Pendekatan **multi-model** sesuai sensitivitas komponen — **IaaS** (*Private Cloud*) untuk database inti dan *vault* biometrik, **PaaS** (*Private PaaS* untuk layanan verifikasi/API internal & *Public PaaS* untuk portal publik *stateless*), serta **SaaS** secara terbatas hanya untuk layanan pendukung non-PII (mis. *helpdesk/ticketing* operasional instansi).

---

## 1. Rekomendasi Deployment Model: Hybrid Cloud

### Pilihan Rekomendasi
**Hybrid Cloud** dengan pemisahan batas tanggung jawab (*security boundary*) yang tegas:
1. **Segmen Private Cloud (Government Private Cloud / Pusat Data Nasional):** Dimiliki, dioperasikan, dan dikendalikan sepenuhnya oleh negara. Seluruh data kependudukan sensitif (*Personally Identifiable Information* / PII: NIK, nama, alamat, serta data biometrik sidik jari, iris, dan wajah) **wajib disimpan dan diproses eksklusif** di segmen ini.
2. **Segmen Public Cloud (Stateless Edge & Bursting Layer):** Hanya digunakan untuk komponen non-sensitif dan *stateless* yang berhadapan langsung dengan lonjakan trafik besar (CDN, WAF/anti-DDoS, portal informasi publik, antrean permintaan terenkripsi, dan *edge load balancer*). **Tidak ada data kependudukan mentah yang disimpan (*zero PII at rest*)** di segmen ini.

### Justifikasi Berdasarkan 5 Karakteristik Esensial NIST SP 800-145

| Karakteristik NIST | Penerapan pada Hybrid Cloud Sistem Kependudukan | Kaitan dengan Kerahasiaan vs Skalabilitas |
|---|---|---|
| **1. On-Demand Self-Service** | Tim operasional Dukcapil pusat/daerah dapat memprovisi *virtual machine*, *container*, atau kuota API secara otomatis melalui portal mandiri (*internal developer/ops portal*) tanpa menunggu pengadaan server fisik berbulan-bulan. | Mempercepat respons saat ada kebutuhan mendadak (mis. pembukaan posko verifikasi daerah baru), namun di segmen *Private* tetap dikontrol ketat oleh *Role-Based Access Control* (RBAC) dan persetujuan keamanan negara. |
| **2. Broad Network Access** | Sistem diakses oleh ribuan instansi (Dukcapil 514 kab/kota, Kepolisian, perbankan untuk KYC) serta masyarakat melalui protokol standar (HTTPS/REST API, web/mobile). | Segmen *Public Cloud* menyerap akses luas dari publik/internet, sementara akses instansi kritis (Dukcapil, Polri, Bank) diarahkan melalui jalur privat terenkripsi (*dedicated interconnect* / VPN / mTLS) menuju *Private Cloud* agar permukaan serangan tetap minimal. |
| **3. Resource Pooling** | Di *Private Cloud*, perangkat keras (komputasi, *storage*, jaringan) dikonsolidasikan secara terpusat untuk seluruh instansi pemerintah sehingga menghilangkan *silo* server daerah, namun tetap terisolasi secara fisik dari pihak eksternal. Di *Public Cloud*, *pool* sumber daya global dipakai hanya untuk menyerap trafik *edge*. | Menjaga **kerahasiaan** karena *resource pooling* data PII hanya berbagi infrastruktur internal negara (bukan *multi-tenant* komersial), sekaligus menjaga **efisiensi biaya** dengan memanfaatkan *pool* publik untuk beban trafik publik. |
| **4. Rapid Elasticity** | Saat lonjakan beban ekstrem (verifikasi DPT Pemilu atau pendaftaran PPDB serentak), lapisan *Public Cloud* melakukan *auto-scaling* (menambah *node* portal, WAF, *rate limiter*, dan *message queue*) dalam hitungan detik untuk menahan lonjakan (*shock absorber*). | Menyelesaikan dilema utama studi kasus: *Private Cloud* memiliki batas kapasitas perangkat keras fisik (*hardware ceiling*), sehingga *Hybrid Cloud* memberikan **skalabilitas elastis** tanpa memaksa negara membeli server berlebih (*over-provisioning*) yang menganggur 90% sepanjang tahun. |
| **5. Measured Service** | Setiap pemanggilan API verifikasi KYC (mis. oleh bank), pemakaian *bandwidth*, komputasi, dan penyimpanan per instansi diukur secara otomatis dan tercatat dalam *audit log*. | Mendukung dua tujuan sekaligus: **tata kelola/biaya** (skema PNBP berbasis kuota akses KYC perbankan) dan **keamanan** (deteksi dini anomali *scraping* data massal apabila satu instansi tiba-tiba melampaui pola akses wajarnya). |

---

## 2. Rekomendasi Service Model per Komponen Sistem

Karena setiap komponen dalam Sistem Data Kependudukan memiliki tingkat sensitivitas data, kebutuhan kontrol, dan pola beban yang berbeda, penerapan **satu service model tunggal untuk seluruh sistem tidak optimal**. Berikut pemetaan *service model* yang direkomendasikan:

| Komponen Sistem | Service Model | Lokasi Segmen | Alasan Teknis & Keamanan |
|---|---|---|---|
| **Database Inti Kependudukan** (NIK, Nama, Alamat, KK) & **Vault Data Biometrik** (Sidik Jari, Iris, Foto Wajah) | **IaaS** (*Infrastructure as a Service*) | **Private Cloud** (Negara) | Membutuhkan kontrol penuh hingga level OS, kernel, konfigurasi jaringan terisolasi (*air-gapped/private subnet*), *patching* mandiri, serta enkripsi disk menggunakan *Hardware Security Module* (HSM) yang kuncinya dikelola 100% oleh negara sesuai amanat UU PDP. |
| **Engine Pencocokan Biometrik (ABIS)** & **Layanan Kriptografi/Tokenisasi** | **IaaS** | **Private Cloud** (Negara) | Memerlukan spesifikasi perangkat keras khusus (klaster CPU/GPU berkecepatan tinggi), optimasi memori tingkat rendah, dan isolasi penuh agar data biometrik mentah tidak pernah meninggalkan infrastruktur negara. |
| **Core API Verifikasi KYC & Layanan Microservices Kependudukan** (cek kecocokan NIK/biometrik, manajemen kuota instansi) | **PaaS** (*Private PaaS / Managed Kubernetes Internal*) | **Private Cloud** (Negara) | Pengembang pemerintah dapat fokus membangun logika bisnis verifikasi (*blind verification*: mengembalikan status *Match/No-Match* tanpa mengirim data mentah) dengan *CI/CD* dan *auto-scaling container* internal tanpa terbebani administrasi OS harian. |
| **Portal Publik & Edge Layer** (Portal cek status pengajuan, informasi layanan, antrean online, CDN, WAF/Anti-DDoS, *Edge API Gateway*) | **PaaS** (*Managed Web/Container/Serverless*) | **Public Cloud** (*Zero PII at Rest*) | Menangani lonjakan trafik masif saat PPDB/Pemilu dengan *rapid elasticity* instan. Komponen ini bersifat *stateless*: hanya menyajikan konten statis, menyaring serangan DDoS/bot, dan meneruskan permintaan terenkripsi melalui *private interconnect* ke Private Cloud. |
| **Layanan Operasional Pendukung Non-Inti** (*Helpdesk/Ticketing* operator Dukcapil & mitra bank, kolaborasi dokumentasi, notifikasi status non-sensitif) | **SaaS** (*Software as a Service*) | **Public Cloud** (Dengan kebijakan *No-PII*) | Efisien secara waktu dan biaya karena tidak perlu membangun aplikasi *ticketing* atau kolaborasi dari nol. **Syarat mutlak:** dilarang keras memasukkan data PII/biometrik warga ke dalam tiket atau sistem SaaS (hanya ID tiket dan metadata teknis teranonimisasi). |

### Diagram Arsitektur Konseptual

Diagram visual resolusi penuh tersedia di [bukti/arsitektur-hybrid-kependudukan.svg](bukti/arsitektur-hybrid-kependudukan.svg).

```mermaid
flowchart LR
    subgraph Pengguna["Pengguna & Ribuan Instansi"]
        PUB["Masyarakat<br/>(PPDB / Pemilu / Cek Status)"]
        INST["Instansi Mitra<br/>(Dukcapil Daerah, Polri, Bank KYC)"]
    end

    subgraph PublicCloud["PUBLIC CLOUD (Stateless Edge — Zero PII at Rest)"]
        WAF["WAF / Anti-DDoS & CDN"]
        PORTAL["Portal Publik & Antrean<br/>(PaaS — Auto-scaling)"]
        SAAS["Helpdesk & Ticketing Non-PII<br/>(SaaS)"]
    end

    subgraph PrivateCloud["GOVERNMENT PRIVATE CLOUD (Kendali Penuh Negara)"]
        GW["Private API Gateway &<br/>Message Queue (Private PaaS)"]
        SVC["Microservices Verifikasi KYC<br/>& Blind Matching (Private PaaS)"]
        ABIS["Engine Biometrik / ABIS<br/>(IaaS + HSM)"]
        DB[("Database Inti Kependudukan<br/>& Vault Biometrik<br/>(IaaS Terenkripsi)")]
        SIEM["Audit Log, SIEM &<br/>Metering (Measured Service)"]
    end

    PUB -->|HTTPS| WAF --> PORTAL
    PORTAL -->|"Dedicated Interconnect<br/>(mTLS, Token Only)"| GW
    INST -->|"Private WAN / VPN + mTLS"| GW
    INST -.->|"Tiket Teknis Tanpa PII"| SAAS
    GW --> SVC
    SVC --> ABIS
    SVC --> DB
    ABIS --> DB
    GW --> SIEM
    SVC --> SIEM
```

---

## 3. Analisis Risiko Spesifik & Mitigasi

Berikut adalah **3 risiko spesifik** yang muncul dari penerapan **Hybrid Cloud** pada konteks **Sistem Data Kependudukan**, beserta langkah mitigasinya:

### Risiko 1: Kebocoran Data PII/Biometrik pada Batas Integrasi Private–Public (*Improper Caching & Log Leakage*)
- **Skenario Spesifik:** Saat jutaan warga mengakses portal cek status PPDB atau verifikasi daftar pemilih, lapisan *edge* di Public Cloud (CDN, *reverse proxy*, atau *application log*) berisiko tanpa sengaja menyimpan (*cache*) payload respons yang memuat NIK/nama/alamat atau mencatat NIK ke dalam *access log* penyedia Public Cloud. Jika terjadi, data pribadi warga negara berada di luar kendali penuh negara dan melanggar UU PDP (UU No. 27/2022).
- **Mitigasi:**
  1. **Prinsip *Zero-PII-at-Rest* di Public Cloud:** Lapisan Public Cloud hanya memproses aset statis, antrean permintaan, dan token sesi acak (*opaque token*).
  2. **Pola *Blind Verification* (Data Minimization):** API verifikasi (terutama untuk KYC bank/PPDB) dirancang hanya mengembalikan respons boolean (`MATCH` / `NOT_MATCH`) atau kode status terenkripsi, bukan mengembalikan *record* lengkap NIK, alamat, dan biometrik.
  3. **Kontrol Header & *Log Scrubbing*:** Wajib menetapkan header HTTP `Cache-Control: no-store, private` pada seluruh *endpoint* dinamis, serta menerapkan *automated Data Loss Prevention (DLP)* dan *log masking* otomatis untuk memblokir pola 16-digit NIK agar tidak pernah tercatat di *log* segmen publik.

### Risiko 2: *Bottleneck* Jalur Interkoneksi & Inkonsistensi Data (*Stale Read*) Saat Lonjakan Pemilu / PPDB
- **Skenario Spesifik:** Ketika musim Pemilu atau PPDB tiba, segmen Public Cloud dapat melakukan *scale-out* dengan cepat, tetapi jika jalur penghubung (*interconnect*) ke Private Cloud jenuh (*saturated*) atau database inti kewalahan menerima lonjakan kueri verifikasi serentak, sistem tetap mengalami *downtime* (*cascade failure*). Di saat yang sama, Dukcapil daerah tetap melakukan transaksi tulis (perekaman e-KTP baru/pindah domisili), yang berisiko menimbulkan *stale data* atau gangguan transaksi penulisan.
- **Mitigasi:**
  1. **Redundant Dedicated Interconnect:** Membangun minimal dua jalur koneksi privat terpisah (*dual-homed* melalui penyedia jaringan berbeda) antara Public Cloud dan Private Cloud guna mencegah *single point of failure* dan memperbesar kapasitas *bandwidth*.
  2. **Asynchronous Queuing & Tiered Rate Limiting:** Menggunakan *message broker/queue* dan *rate limiter* berbasis prioritas SLA—misalnya akses layanan darurat dan Dukcapil/Pemilu mendapat prioritas jalur utama, sedangkan verifikasi *batch* KYC perbankan dibatasi kuotanya (*throttling*) saat beban puncak.
  3. **Pemisahan Beban Baca–Tulis (CQRS / Read Replicas):** Menempatkan *read-only replicas* terisolasi di dalam Private Cloud khusus untuk melayani kueri verifikasi massal (KYC/PPDB), sehingga transaksi perekaman dan pembaruan data kependudukan di database utama tetap konsisten dan tidak terganggu.

### Risiko 3: Penyalahgunaan Akses oleh Ribuan Instansi Mitra (*Compromised Partner Credentials / Mass Scraping*)
- **Skenario Spesifik:** Sistem diakses oleh ribuan entitas berbeda (Dukcapil kabupaten/kota, kepolisian, hingga kantor cabang perbankan). Jika kredensial API milik satu bank atau operator daerah bocor (*compromised*), penyerang dapat menyedot (*scraping*) data kependudukan secara masif melalui jalur akses resmi, padahal data biometrik bersifat permanen (*irrevocable* — tidak bisa di-reset seperti kata sandi).
- **Mitigasi:**
  1. **Zero Trust & Mutual TLS (mTLS):** Setiap instansi wajib diautentikasi menggunakan sertifikat klien unik (mTLS), *IP whitelisting* ketat, dan token akses berumur pendek (*short-lived JWT*) dengan hak akses paling minimal (*least privilege* — bank hanya boleh verifikasi *match/no-match*, tidak boleh membaca data biometrik mentah).
  2. **Deteksi Anomali Berbasis *Measured Service*:** Memanfaatkan *metering* akses *real-time* yang terhubung ke SIEM untuk memblokir otomatis (*circuit breaker*) kredensial instansi apabila terdeteksi lonjakan kueri abnormal (mis. ribuan kueri berurutan pada tengah malam).
  3. **Audit Trail Tak Terubah (*Immutable Logging*):** Mencatat setiap akses (siapa instansinya, kapan, tujuan verifikasi, hasil) pada penyimpanan *append-only* di Private Cloud guna mendukung investigasi forensik dan kepatuhan audit UU PDP.

---

## 4. Perbandingan dengan Alternatif yang Ditolak

### Alternatif Utama yang Ditolak: **Public Cloud Murni**

Meskipun Public Cloud murni menawarkan *rapid elasticity* terbaik, biaya awal rendah, dan jangkauan jaringan global (*broad network access*), model ini **ditolak** untuk Sistem Data Kependudukan karena alasan mendasar berikut:

1. **Pelanggaran Kedaulatan Data & Kendali Penuh Negara:** Persyaratan utama studi kasus menegaskan bahwa data kependudukan **tidak boleh berada di infrastruktur yang tidak terkendali penuh oleh negara**. Pada Public Cloud murni, perangkat keras fisik, *hypervisor*, dan operasional pusat data dikendalikan oleh vendor komersial (yang sebagian besar tunduk pada yurisdiksi hukum asing, seperti CLOUD Act), sehingga bertentangan dengan prinsip kedaulatan data strategis dan kepatuhan ketat UU PDP.
2. **Risiko *Multi-Tenancy* Fisik pada Data Biometrik yang *Irrevocable*:** Data biometrik (sidik jari, iris, wajah) tidak dapat diganti jika bocor. Menempatkan database inti di lingkungan *multi-tenant* publik memperbesar permukaan serangan (mis. kerentanan *hypervisor*, *side-channel attack*, atau kesalahan konfigurasi IAM/storage yang mengekspos data ke internet publik).
3. **Ketergantungan Vendor (*Vendor Lock-in*) & Risiko Biaya Egress:** Memindahkan petabyte data kependudukan dan biometrik jika terjadi perubahan kebijakan, sengketa kontrak, atau kenaikan tarif *data egress* saat diakses ribuan instansi setiap hari sangat sulit dan berisiko melumpuhkan layanan publik nasional.

### Perbandingan Ringkas Antar Model Deployment

| Aspek Evaluasi | **Hybrid Cloud (Dipilih)** | **Public Cloud Murni (Ditolak)** | **Private Cloud Murni (Pembanding)** |
|---|---|---|---|
| **Kendali Penuh Negara atas Data PII/Biometrik** | **Sangat Tinggi** (100% di Private Cloud negara) | **Rendah** (infrastruktur dikelola vendor eksternal) | **Sangat Tinggi** (100% di Private Cloud negara) |
| **Rapid Elasticity (Lonjakan Pemilu / PPDB)** | **Tinggi** (Public Cloud menyerap lonjakan *edge/portal*) | **Sangat Tinggi** | **Terbatas** (terbentur batas kapasitas fisik/*hardware ceiling*) |
| **Efisiensi Biaya Infrastruktur** | **Optimal** (bayar *bursting* publik hanya saat lonjakan) | **Tinggi di awal**, rawan bengkak di biaya *egress* | **Rendah** (harus *over-provisioning* server fisik demi puncak musiman) |
| **Kepatuhan UU PDP & Kedaulatan Data** | **Memenuhi** (dengan arsitektur *Zero-PII* di segmen publik) | **Tidak Memenuhi** syarat kendali penuh negara | **Memenuhi** |

*(Catatan: **Private Cloud Murni** sebenarnya memenuhi aspek kerahasiaan, tetapi kurang tepat dibanding **Hybrid Cloud** karena memaksa negara berinvestasi perangkat keras raksasa yang menganggur di luar musim Pemilu/PPDB dan tetap rentan *downtime* jika lonjakan trafik melampaui kapasitas fisik yang disiapkan.)*
