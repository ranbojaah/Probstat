# Manual Book — Smart Food Inventory & Supply Chain

> File ini berisi **2 bagian**:
> 1. **Panduan Bentuk Tampilan Manual Book yang Baik** (sebagai acuan saat merapikan ke Word, Google Docs, Canva, atau PDF).
> 2. **Draf Lengkap Manual Book Siap Pakai** yang sudah disesuaikan dengan versi desktop **`SmartFoodInventory.exe`** dan seluruh tampilan terbaru aplikasi.

---

## BAGIAN A — Panduan Bentuk Tampilan Manual Book yang Baik

Agar *manual book* terlihat profesional, rapi, dan mudah dimengerti pengguna awam:

1. **Struktur Halaman Standar:**
   - **Halaman Sampul (Cover):** Judul aplikasi, subjudul, nama & NIM tim pengembang, dan tahun.
   - **Daftar Isi:** Memuat seluruh bab & subbab beserta nomor halaman.
   - **Alur Membaca Alami:** Pendahuluan → Cara Menjalankan (`SmartFoodInventory.exe`) → Mengenal Tampilan → Panduan Langkah demi Langkah per Menu → Kamus Istilah → FAQ & Pemecahan Masalah.
2. **Tipografi & Warna Konsisten:**
   - Gunakan 1 jenis font sans-serif yang bersih (**Inter**, **Poppins**, atau **Calibri/Segoe UI**), ukuran isi `11 pt`, spasi baris `1.15–1.5`, margin `2,5 cm`.
   - Samakan aksen warna dengan aplikasi: **Biru (`#2563EB`)** untuk judul/tombol utama, **Hijau (`#16A34A`)** untuk status Aman, **Oranye (`#D97706`)** untuk Segera Dikonsumsi, dan **Merah (`#DC2626`)** untuk Kritis.
3. **Gaya Penulisan & Visual Teks:**
   - Gunakan langkah bernomor dengan kalimat perintah singkat dan jelas.
   - Manfaatkan **tabel ringkasan**, **daftar poin**, dan kotak **Tips / Catatan / Peringatan** agar halaman tetap terstruktur rapi dan mudah dipindai tanpa gambar.

---

## BAGIAN B — Isi Lengkap Manual Book

---

# BUKU PANDUAN PENGGUNA (*USER MANUAL*)
## Smart Food Inventory & Supply Chain
**Sistem Pengelolaan Stok Bahan Baku, Prediksi Masa Simpan, dan Perencanaan Pengadaan**

**Tim Pengembang:**
- Natasya Ramadhani (2403264)
- Niranti Salmanabilah (2401336)
- Rasya Fadil Ardiano (2400447)
- Zahran Faiz Salman (2404754)

---

### Daftar Isi
1. [Bab 1 — Pendahuluan](#bab-1--pendahuluan)
2. [Bab 2 — Persiapan & Cara Menjalankan Aplikasi](#bab-2--persiapan--cara-menjalankan-aplikasi)
3. [Bab 3 — Mengenal Antarmuka & Alur Kerja Utama](#bab-3--mengenal-antarmuka--alur-kerja-utama)
4. [Bab 4 — Panduan Penggunaan Setiap Menu](#bab-4--panduan-penggunaan-setiap-menu)
   - [4.1 Dashboard](#41-dashboard)
   - [4.2 Inventaris (Stok Bahan)](#42-inventaris-stok-bahan)
   - [4.3 Peramalan (Prediksi Kebutuhan Bahan)](#43-peramalan-prediksi-kebutuhan-bahan)
   - [4.4 Pengadaan (Perencanaan Pengadaan)](#44-pengadaan-perencanaan-pengadaan)
   - [4.5 Evaluasi (Simulasi & Evaluasi Kebijakan)](#45-evaluasi-simulasi--evaluasi-kebijakan)
   - [4.6 Menu Pendukung (Pemasok, Dataset, Laporan & Ekspor, Tentang)](#46-menu-pendukung-pemasok-dataset-laporan--ekspor-tentang)
5. [Bab 5 — Kamus Istilah (Glosarium)](#bab-5--kamus-istilah-glosarium)
6. [Bab 6 — Pemecahan Masalah (FAQ & Troubleshooting)](#bab-6--pemecahan-masalah-faq--troubleshooting)
7. [Referensi Dataset](#referensi-dataset)

---

## Bab 1 — Pendahuluan

### 1.1 Tentang Aplikasi
**Smart Food Inventory & Supply Chain** adalah aplikasi desktop berbahasa Indonesia yang membantu pengelola dapur, restoran, usaha kuliner, maupun gudang bahan makanan menjaga ketersediaan bahan baku yang mudah rusak (*perishable*), seperti ayam, daging sapi, domba, daging giling, serta bahan pangan lainnya.

Aplikasi ini dirancang untuk menjawab **3 pertanyaan utama operasional**:
1. **Bahan yang ada di penyimpanan tahan berapa hari dan mana yang harus dipakai duluan?**
2. **Kapan harus memesan ulang ke pemasok dan berapa kg yang harus dibeli?**
3. **Berapa stok maksimal yang aman disimpan agar bahan tidak keburu busuk?**

### 1.2 Manfaat Utama
- Mengurangi bahan makanan yang terbuang (*food waste*) melalui urutan pakai otomatis **FEFO** (*First-Expired, First-Out* — yang paling cepat habis masa simpannya dipakai lebih dulu).
- Menghindari kehabisan bahan baku (*stockout*) saat permintaan tinggi (seperti akhir pekan atau hari besar) lewat perhitungan batas pesan ulang dan stok pengaman.
- Memudahkan pelaporan stok dan rencana pembelian dengan ekspor satu klik ke format **CSV** dan **PDF**.

### 1.3 Catatan Keamanan Pangan
> **Peringatan:** Estimasi masa simpan pada aplikasi ini dihitung dari panduan acuan dataset **USDA FoodKeeper** dan bukan jaminan mutlak keamanan pangan. Selalu periksa kondisi fisik bahan (bau, warna, tekstur), suhu aktual tempat penyimpanan, serta tanggal kedaluwarsa pada kemasan.

---

## Bab 2 — Persiapan & Cara Menjalankan Aplikasi

### 2.1 Menjalankan Versi Desktop (`SmartFoodInventory.exe`) — *Cara Termudah*
Pengguna umum **tidak perlu menginstal Python** atau aplikasi tambahan apa pun.

**Kebutuhan sistem:** Windows 10/11 (64-bit) dengan Microsoft Edge atau Google Chrome terpasang.

1. Unduh file **`SmartFoodInventory.exe`** dari tautan yang dibagikan tim pengembang.
2. Buat satu folder tersendiri (misalnya `Documents\SmartFood`) lalu pindahkan `SmartFoodInventory.exe` ke dalamnya agar database lokal (`storage\inventaris.db`) tersimpan rapi di folder yang sama.
3. Klik ganda **`SmartFoodInventory.exe`**.
4. Jika muncul peringatan Windows *"Windows protected your PC"* (SmartScreen), klik **More info** lalu klik **Run anyway**.
5. Tunggu sekitar **5–15 detik** hingga jendela aplikasi desktop terbuka secara otomatis (tampilan bersih tanpa tab browser dan tanpa address bar).
6. Untuk mengakhiri penggunaan, cukup tutup jendela aplikasi. Seluruh data stok tersimpan otomatis di folder `storage\` di sebelah file `.exe`.

### 2.2 Menjalankan dari Kode Sumber (Khusus Pengembang / Python)
**Kebutuhan sistem:** Python **3.10–3.13** (disarankan Python 3.12).

1. Buka terminal **PowerShell** dan masuk ke folder proyek:
   ```powershell
   cd d:\TUGAS\Projek\smart_food_app
   ```
2. Buat dan aktifkan *virtual environment* (cukup sekali):
   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   ```
3. Pasang dependensi dan jalankan aplikasi:
   ```powershell
   pip install -r requirements.txt
   streamlit run app.py
   ```
4. Buka **`http://localhost:8501`** di browser. Tekan **`Ctrl + C`** di terminal untuk menghentikan server.

---

## Bab 3 — Mengenal Antarmuka & Alur Kerja Utama

### 3.1 Struktur Menu Navigasi (Sidebar)
Di sisi kiri layar terdapat **6 menu utama**:

| Menu | Fungsi Singkat |
|---|---|
| **Dashboard** | Ringkasan kondisi stok hari ini, bahan yang perlu dipesan, dan urutan bahan yang harus dipakai lebih dulu |
| **Inventaris** | Mencatat stok masuk, menerima pesanan dari pemasok, serta menandai bahan yang sudah habis atau rusak |
| **Peramalan** | Melihat perkiraan kebutuhan bahan beberapa hari ke depan dan menambahkan faktor acara/event |
| **Pengadaan** | Menghitung saran jumlah pembelian, batas pesan ulang, batas anti basi, dan membuat pesanan ke pemasok |
| **Evaluasi** | Membandingkan 3 kebijakan pengelolaan stok lewat simulasi untuk melihat keseimbangan stok vs bahan terbuang |
| **Tentang** | Informasi ringkas sistem, daftar tim pengembang, dan sitasi dataset |

> **Tips:** Menu pendukung seperti **Laporan & Ekspor**, **Pemasok & Pesanan**, **Kelola Data**, **Perkiraan Masa Simpan**, dan **Statistik Masa Simpan** dapat dibuka langsung lewat tombol tautan pada halaman terkait.

### 3.2 Arti Kode Warna Status Bahan

| Warna & Status | Arti | Tindakan yang Disarankan |
|---|---|---|
| 🟢 **Aman** | Masa simpan masih cukup panjang | Simpan sesuai suhu ideal dan ikuti urutan pakai |
| 🟠 **Segera Dikonsumsi** | Mendekati batas masa simpan atau sisa tanggal kemasan ≤ 3 hari | Prioritaskan untuk segera dimasak/dipakai |
| 🔴 **Kritis** | Sudah mencapai atau melewati batas estimasi / kedaluwarsa kemasan | Periksa kondisi fisik segera; jika ragu, jangan dikonsumsi |
| ⚪ **Belum Dapat Diestimasi** | Dataset tidak memiliki angka hari untuk lokasi tersebut dan tanggal kemasan kosong | Isi tanggal kedaluwarsa dari kemasan agar status dapat dihitung |

### 3.3 Alur Kerja Penggunaan Sehari-hari (3 Langkah)

```text
[1. INVENTARIS] Catat stok bahan yang masuk (atau klik "Coba pakai contoh")
       │
       ▼
[2. PENGADAAN / DASHBOARD] Cek bahan yang perlu dibeli → Klik "Buat Pesanan"
       │                   (Pesanan tercatat di Dashboard sebagai "Sedang Dikirim")
       ▼
[3. INVENTARIS] Saat barang tiba dari pemasok → Klik "Terima pesanan (masuk stok)"
                           (Stok & urutan pakai di Dashboard otomatis terbarui)
```

---

## Bab 4 — Panduan Penggunaan Setiap Menu

### 4.1 Dashboard
Halaman **Dashboard** adalah tampilan pertama saat aplikasi dibuka. Halaman ini merangkum kondisi seluruh stok dan kebutuhan pembelian hari ini.

**Langkah penggunaan:**
1. **Panduan Singkat:** Klik *"Cara pakai singkat (3 langkah)"* di bagian atas jika baru pertama kali memakai aplikasi.
2. **Tautan Cepat:** Klik **"Laporan & Ekspor"** untuk membuka halaman unduh laporan CSV atau PDF.
3. **5 Kartu Ringkasan:**
   - *Stok di bawah batas pesan ulang* → jumlah bahan yang stoknya sudah menipis.
   - *Berisiko habis (1–3 hari)* → bahan yang diperkirakan habis dalam 3 hari ke depan.
   - *Bahan Kritis (masa simpan)* → jumlah bahan yang sudah mencapai/melewati batas pakai.
   - *Perkiraan barang terbuang* → estimasi kg bahan yang berisiko terbuang jika tidak sempat dipakai.
   - *Target tingkat layanan* → target persentase hari dengan stok mencukupi (default 95%).
4. **Tabel Perlu Dipesan Hari Ini:** Menampilkan stok sekarang, saran pesan (kg), cukup untuk berapa hari, dan pemasoknya.
   - Klik **"Buat pesanan otomatis untuk semua item yang perlu dipesan hari ini"** jika ingin langsung membuat pesanan sekaligus.
   - Buka lipatan **"Rincian stok, batas pesan ulang, dan masa simpan"** untuk melihat kolom *Sedang Dikirim*, *Batas Pesan Ulang*, *Batas Anti Basi*, serta grafik perbandingannya.
5. **Bahan yang Dipakai Lebih Dulu:** Menampilkan 5 bahan teratas yang harus digunakan lebih dulu berdasarkan sisa hari terkecil.
6. **Grafik Status & Daftar Mendekati Batas:** Menampilkan diagram donat status stok bahan, histogram distribusi masa simpan, serta tabel bahan berstatus *Segera Dikonsumsi* atau *Kritis*.

---

### 4.2 Inventaris (Stok Bahan)
Halaman **Inventaris** digunakan untuk mencatat bahan masuk, menerima barang kiriman dari pemasok, dan mengeluarkan bahan yang sudah habis atau rusak.

#### A. Menambah Bahan Baru
1. Klik **"Tambah bahan"** (atau klik **"Coba pakai contoh"** untuk mencoba aplikasi dengan data contoh).
2. Pilih **Produk acuan** (gunakan filter kategori agar pencarian lebih cepat).
3. Isi **Nama bahan** (opsional, bahasa Indonesia), **Jumlah**, **Satuan**, **Lokasi penyimpanan** (*Suhu Ruang*, *Kulkas*, atau *Freezer*), dan **Suhu penyimpanan**.
4. Pilih **Tanggal diterima**. Jika kemasan memiliki tanggal kedaluwarsa, centang **"Ada tanggal kedaluwarsa pada kemasan"** lalu pilih tanggalnya.
5. Klik **"Simpan"**.

#### B. Mencari, Menyaring, dan Memperbarui Bahan
1. Ketik nama bahan pada kolom **"Cari bahan"**, atau buka *"Saring daftar"* untuk menyaring berdasarkan jenis bahan, tempat simpan, atau kondisi.
2. Bahan di urutan paling atas adalah yang **sebaiknya dipakai lebih dulu**.
3. Centang satu atau beberapa baris di tabel untuk memunculkan 4 tombol aksi:
   - **Ubah data** *(khusus 1 baris terpilih)* — memperbaiki jumlah, lokasi, atau tanggal.
   - **Hapus** — menghapus data karena salah input.
   - **Sudah habis dipakai** — mengeluarkan bahan yang habis terpakai dengan baik dan mencatatnya ke riwayat.
   - **Buang: rusak/busuk** — mengeluarkan bahan yang rusak sebelum terpakai dan mencatatnya ke riwayat.

#### C. Menerima Pesanan dari Pemasok
1. Jika ada pesanan aktif yang dibuat dari halaman **Pengadaan** atau **Dashboard**, kotak **"Pesanan Pembelian Siap Diterima"** akan muncul di bagian atas halaman **Inventaris**.
2. Pilih nomor pesanan yang tiba dan lokasi penyimpanannya (*Kulkas* / *Freezer* / *Suhu Ruang*).
3. Klik **"Terima pesanan (masuk stok)"**. Barang otomatis masuk menjadi stok baru dengan tanggal hari ini.

---

### 4.3 Peramalan (Prediksi Kebutuhan Bahan)
Halaman **Peramalan** membantu memperkirakan berapa banyak bahan yang akan dibutuhkan selama beberapa hari ke depan berdasarkan riwayat permintaan.

**Langkah penggunaan:**
1. Pilih **Bahan baku** (Ayam, Domba, Daging Sapi, Daging Giling, atau Daging Total), **Satuan** (`porsi` atau `kg`), dan jumlah hari prediksi.
2. Baca **3 kartu ringkasan**: *Total kebutuhan*, *Rata-rata per hari*, dan *Kebutuhan tertinggi* beserta tanggal puncaknya.
3. **Menambahkan Faktor Acara/Event (Opsional):** Jika akan ada hari besar seperti Ramadan, Lebaran, atau tahun baru, buka pengaturan acara, masukkan rentang tanggal, persentase kenaikan, dan keterangan, lalu simpan.
4. **Melihat Detail Statistik (Opsional):** Buka lipatan *"Detail statistik dan kualitas data"*, *"Detail statistik pola mingguan"*, atau *"Detail statistik pola bulanan"* pada tab riwayat untuk melihat hasil uji normalitas Shapiro-Wilk, uji Kruskal-Wallis, dan rumus indeks musiman.

> **Catatan:** Angka di halaman Peramalan adalah **perkiraan kebutuhan pemakaian**, bukan langsung jumlah yang harus dibeli. Untuk menghitung jumlah pembelian bersih, gunakan halaman **Pengadaan**.

---

### 4.4 Pengadaan (Perencanaan Pengadaan)
Halaman **Pengadaan** adalah halaman inti untuk menentukan **berapa kg bahan yang sebaiknya dibeli** agar stok selalu cukup sekaligus tidak keburu basi.

**Langkah cepat (3 langkah utama):**
1. **Pilih Bahan, Lokasi, dan Hari:**
   - Pilih salah satu dari 5 bahan utama pada dropdown **Bahan baku**.
   - *(Opsional)* Untuk merencanakan bahan lain di luar 5 bahan utama (sayur, susu, telur, seafood, dll.), centang **"Tampilkan bahan lain dari daftar FoodKeeper (Mode Manual)"**, lalu isi perkiraan pemakaian harian (`kg/hari`) dan tingkat fluktuasi (`CV`).
   - Pilih **Lokasi penyimpanan** dan **Hari pemesanan** (otomatis terpilih hari ini).
2. **Baca 4 Kartu Ringkasan:**
   - **Saran jumlah beli:** jumlah kg yang direkomendasikan untuk dipesan sekarang.
   - **Stok saat ini:** stok tersedia di inventaris ditambah pesanan yang sedang dikirim.
   - **Batas pesan ulang (ROP):** batas minimum stok; jika stok di bawah angka ini, sebaiknya segera pesan.
   - **Batas maksimal (anti basi):** batas maksimal stok agar seluruh bahan habis dipakai sebelum melewati masa simpannya.
3. **Buat Pesanan:**
   - Sesuaikan kolom **"Jumlah dipesan (kg)"** bila perlu, lalu klik **"Buat Pesanan ke [Nama Pemasok]"**.
   - Pesanan tercatat sebagai *Sedang Dikirim* di Dashboard dan siap diterima di halaman **Inventaris** saat barang datang.

**Opsi lanjutan (terlipat rapi di bawah tombol pesan):**
- **Sesuaikan pengaturan:** mengubah masa simpan aman, waktu kirim pemasok, target ketersediaan (%), jarak cek stok, dan simulasi stok.
- **Lihat jadwal mingguan, grafik & perkiraan bulanan:** melihat tabel perbandingan Senin–Minggu, grafik perbandingan, serta perkiraan kebutuhan 30 hari per bulan (Jan–Des) dan frekuensi belanja minimal.
- **Analisis biaya (Newsvendor) & rumus perhitungan:** menghitung kuantitas optimal $Q^*$ dari biaya kehabisan stok ($C_u$) dan biaya bahan busuk ($C_o$), lengkap dengan rumus LaTeX dan substitusi angka hari terpilih.

---

### 4.5 Evaluasi (Simulasi & Evaluasi Kebijakan)
Halaman **Evaluasi** membandingkan kinerja 3 kebijakan pengaturan stok secara kuantitatif:
- **Kebijakan A (Naif):** memesan sebesar rata-rata harian tetap.
- **Kebijakan B:** memakai batas pesan ulang + stok pengaman, *tanpa* batas masa simpan.
- **Kebijakan C (Usulan):** memakai batas pesan ulang + stok pengaman + **batas masa simpan (anti basi)**.

**Langkah penggunaan:**
1. Pilih **Bahan yang disimulasikan** dan **Metode evaluasi** (*Backtest* menggunakan riwayat permintaan, atau *Monte Carlo* untuk menguji variasi permintaan acak).
2. *(Opsional)* Sesuaikan parameter target ketersediaan, waktu kirim, masa simpan, serta biaya risiko pada bagian pengaturan simulasi.
3. Perhatikan kotak hijau **"Kebijakan paling ekonomis"**, tabel perbandingan (*Hari dengan Stok Cukup %*, *Permintaan Terpenuhi %*, *Bahan Terbuang kg*, *Total Biaya Rp*), dan dua grafik di bawahnya.

---

### 4.6 Menu Pendukung (Pemasok, Dataset, Laporan & Ekspor, Tentang)
1. **Pemasok & Pesanan** *(tautan di halaman Pengadaan)*: Menambah/menghapus pemasok, mengatur waktu kirim (*lead time*), keandalan, harga per kg, jumlah pesan minimum (*MOQ*), serta memantau riwayat pesanan pembelian.
2. **Kelola Data / Dataset** *(tautan di halaman Pengadaan)*: Mengunggah file CSV permintaan harian baru, mengubah pemetaan produk FoodKeeper dan asumsi gram per porsi, serta mengelola dataset referensi FoodKeeper.
3. **Laporan & Ekspor** *(tautan di halaman Dashboard)*: Mengunduh **CSV Rencana Pengadaan**, **CSV Inventaris**, **CSV Statistik Masa Simpan**, serta **PDF Laporan Lengkap** dalam satu klik.
4. **Tentang** *(menu paling bawah di Sidebar)*: Menampilkan profil tim pengembang, ringkasan sistem, dan sitasi dataset.

---

## Bab 5 — Kamus Istilah (Glosarium)

| Istilah | Arti Sederhana untuk Pengguna Awam |
|---|---|
| **Urutan Pakai / FEFO** | *First-Expired, First-Out* — aturan memakai bahan yang paling cepat habis masa simpannya lebih dulu |
| **Batas Pesan Ulang (ROP)** | *Reorder Point* — batas jumlah stok minimum; jika stok turun di bawah angka ini, saatnya memesan lagi |
| **Stok Pengaman (Safety Stock)** | Stok cadangan ekstra untuk berjaga-jaga saat penjualan mendadak ramai atau kiriman pemasok terlambat |
| **Batas Anti Basi ($S_{\text{cap}}$)** | Jumlah stok tertinggi yang boleh disimpan agar seluruh bahan habis dipakai sebelum melewati masa simpannya |
| **Sedang Dikirim (Pipeline)** | Total bahan yang sudah dipesan ke pemasok tetapi fisiknya belum tiba di gudang |
| **Waktu Kirim (Lead Time)** | Lama waktu (dalam hari) sejak pesanan dibuat sampai barang tiba di tempat penyimpanan |
| **MOQ** | *Minimum Order Quantity* — jumlah minimal pembelian (kg) yang disyaratkan pemasok |
| **Mode Data vs Mode Manual** | *Mode Data* memakai riwayat penjualan nyata; *Mode Manual* memakai perkiraan pemakaian yang diisi sendiri oleh pengguna |
| **Backtest & Monte Carlo** | Metode pengujian kebijakan stok: *Backtest* menguji pada data riwayat asli, sedangkan *Monte Carlo* menguji pada ribuan skenario acak |

---

## Bab 6 — Pemecahan Masalah (FAQ & Troubleshooting)

| Kendala yang Sering Ditemui | Penyebab & Cara Mengatasi |
|---|---|
| Muncul peringatan **"Windows protected your PC"** saat membuka `.exe` | Wajar terjadi pada file `.exe` yang belum memiliki sertifikat digital berbayar. **Solusi:** Klik **More info** lalu klik **Run anyway**. |
| Jendela tidak langsung muncul setelah klik ganda `SmartFoodInventory.exe` | File `.exe` sedang mengekstrak paket aplikasi di latar belakang. **Solusi:** Tunggu sekitar **5–15 detik** tanpa mengklik ulang berkali-kali. |
| Status bahan muncul **"Belum Dapat Diestimasi"** | Dataset FoodKeeper tidak memiliki angka hari untuk kombinasi produk dan lokasi simpan tersebut. **Solusi:** Ganti lokasi penyimpanan (misalnya ke Kulkas/Freezer) atau centang *"Ada tanggal kedaluwarsa pada kemasan"* dan isi tanggalnya. |
| Muncul peringatan **"Target stok melebihi batas masa simpan"** di halaman Pengadaan | Masa simpan bahan segar sangat singkat (misal ayam di kulkas 1–2 hari) sehingga tidak bisa menimbun stok banyak. **Solusi:** Pesan lebih sering (harian), simpan cadangan lonjakan di **Freezer**, atau terima target layanan yang sedikit lebih rendah. |
| **Saran jumlah beli = 0 kg** | Jumlah `Stok saat ini + Sedang Dikirim` sudah mencukupi kebutuhan atau sudah menyentuh batas anti basi. Tidak perlu memesan lagi hari ini. |
| Tombol **"Ubah data"** tidak bisa diklik di halaman Inventaris | Anda sedang mencentang lebih dari 1 baris di tabel. **Solusi:** Sisakan centang pada **1 baris saja** untuk mengubah data. |

---

## Referensi Dataset
1. **Dataset Permintaan Harian (CC BY 4.0):**  
   Taigel, F., & Meller, J. (2020). *Data for: Machine learning for inventory management: Analyzing two concepts to get from data to decisions*. Mendeley Data, V1. https://doi.org/10.17632/7s3ys9ntnz.1
2. **Dataset Acuan Masa Simpan:**  
   U.S. Department of Agriculture (USDA) Food Safety and Inspection Service — *FoodKeeper Data*.
