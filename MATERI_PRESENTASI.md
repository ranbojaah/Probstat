# Materi Presentasi — Smart Food Inventory & Supply Chain

Dokumen ini disusun sebagai **panduan presentasi per halaman (page)** beserta **seluruh rumus Probabilitas & Statistika**, contoh hitungan nyata dari dataset, dan **poin jawaban cepat** jika ditanya dosen saat sesi tanya jawab.

---

## Slide Pembuka — Identitas & Ringkasan Proyek

- **Judul:** *Smart Food Inventory & Supply Chain: Sistem Ketersediaan Bahan Baku Pangan Mudah Rusak Berbasis Probabilitas dan Statistika*
- **Dosen Pembimbing:** Dr. Muh. Asriadi AM, S.Pd., M.Pd.
- **Tim Pengembang:**
  1. Natasya Ramadhani (2403264)
  2. Niranti Salmanabilah (2401336)
  3. Rasya Fadil Ardiano (2400447)
  4. Zahran Faiz Salman (2404754)
- **Masalah Inti (*Trade-off*):**
  - Stok terlalu **sedikit** $\rightarrow$ kehabisan bahan baku (*stockout*), kehilangan penjualan.
  - Stok terlalu **banyak** $\rightarrow$ bahan keburu **busuk** (*food waste*) sebelum sempat terpakai.
- **3 Pertanyaan yang Dijawab Aplikasi:**
  1. *Bahan tahan berapa hari dan mana yang harus dipakai duluan?*
  2. *Kapan harus pesan ulang dan berapa kg yang harus dibeli?*
  3. *Berapa batas stok maksimal agar tidak busuk?*
- **2 Sumber Dataset Nyata:**
  - **USDA FoodKeeper** (661 produk, 25 kategori, 1.983 kombinasi produk $\times$ lokasi) $\rightarrow$ acuan masa simpan.
  - **Mendeley Data — Taigel & Meller (2020), CC BY 4.0** (760 hari, 4 Okt 2013 – 7 Nov 2015) $\rightarrow$ riwayat permintaan harian ayam, domba (*lamm*), steak, dan *koefte*. *(Asumsi konversi porsi ke gram: ayam 200 g, lamm 200 g, steak 250 g, koefte 150 g).*

---

## Penjelasan Tiap Halaman Menu Utama (Sidebar)

---

### Page 1 — Dashboard (`views/dashboard.py`)

**Yang dijelaskan saat presentasi:**
- Halaman pemantauan harian (*control tower*) untuk melihat kondisi stok sekaligus keputusan belanja hari ini.
- Memuat **panduan 3 langkah**, **5 kartu KPI** (*Stok di bawah batas pesan ulang*, *Berisiko habis 1–3 hari*, *Bahan Kritis*, *Perkiraan barang terbuang*, *Target tingkat layanan*), **Tabel Perlu Dipesan Hari Ini** (dengan tombol pesan otomatis), grafik **Stok vs Batas Pesan Ulang vs Batas Anti Basi**, daftar **Bahan yang Dipakai Lebih Dulu**, diagram donat status, dan histogram distribusi masa simpan.
- Memiliki tautan cepat ke **Laporan & Ekspor (CSV/PDF)**.

**Rumus di balik Dashboard:**
- **Kecukupan stok (hari):**
  $$\text{Cukup Untuk (hari)} = \frac{I + I_{\text{pipeline}}}{\bar{d}_h}$$
  *(dengan $I$ = stok tersedia saat ini, $I_{\text{pipeline}}$ = pesanan sedang dikirim, $\bar{d}_h$ = rata-rata pemakaian hari ini).*
- **Indikator Perlu Pesan Ulang:** aktif bila $I + I_{\text{pipeline}} < \text{ROP}_h$.
- **Skala Logaritmik Histogram:** mengelompokkan masa simpan dengan transformasi $\log_{10}(t)$ karena rentang masa simpan sangat lebar (dari 1 hari hingga ratusan hari).

---

### Page 2 — Inventaris / Stok Bahan (`views/inventaris.py`)

**Yang dijelaskan saat presentasi:**
- Tempat mencatat bahan masuk (atau klik *Coba pakai contoh*), menerima barang kiriman dari pemasok (**Terima pesanan**), serta mencatat bahan yang **Sudah habis dipakai** atau **Buang: rusak/busuk** (yang otomatis masuk ke data historis survival).
- Daftar stok otomatis diurutkan menggunakan aturan **FEFO (*First-Expired, First-Out*)** — bahan dengan sisa masa simpan paling pendek diletakkan di urutan paling atas.

**Rumus di balik Inventaris:**
- **Umur bahan & Sisa masa simpan:**
  $$a = \max(\text{hari ini} - \text{tanggal diterima},\ 0), \qquad \mu = \frac{a_{\min} + b_{\max}}{2}, \qquad \text{Sisa} = \lceil \mu \rceil - a$$
  Jika pengguna mengisi tanggal kedaluwarsa kemasan, dipakai batas **paling awal** antara estimasi dataset dan tanggal kemasan.
- **Aturan Status:**
  - **Kritis:** $\text{Sisa} \le 0$ atau lewat tanggal kemasan.
  - **Segera Dikonsumsi:** $a \ge \lceil a_{\min} \rceil$, atau $\text{Sisa} \le \max(1,\; 25\%\mu)$, atau $P(h=3) \ge 50\%$, atau sisa kemasan $\le 3$ hari.
  - **Aman:** di luar kondisi di atas.
- **Perkiraan Barang Terbuang (*Expected Waste* FEFO):**
  $$h_{\text{habis}, i} = \frac{\sum_{j \le i} q_j}{\bar{d}}, \qquad \text{Est. Terbuang}_i = q_i \cdot P\bigl(a_i < T \le a_i + h_{\text{habis}, i} \mid T > a_i\bigr)$$
  *(Antrean stok $q_j$ dikonsumsi berurutan dari yang paling cepat basi; peluang melewati batas dihitung dari model Distribusi Seragam).*

---

### Page 3 — Peramalan / Prediksi Kebutuhan Bahan (`views/permintaan.py`)

**Yang dijelaskan saat presentasi:**
- Menganalisis riwayat permintaan 760 hari untuk menjawab pola permintaan dan meramalkan kebutuhan beberapa hari ke depan (beserta **Faktor Acara/Event** manual untuk Ramadan/Lebaran/Tahun Baru).
- **Temuan statistik terpenting dari data:**
  - Permintaan **tidak berdistribusi normal** (Shapiro-Wilk ayam $p \approx 6{,}6 \times 10^{-15}$, daging $p \approx 2{,}6 \times 10^{-18}$).
  - Pola **hari-dalam-minggu sangat kuat** (Kruskal-Wallis ayam $H \approx 299{,}3$, $p \approx 10^{-61}$; Sabtu **46,6 porsi** $\approx 2{,}2\times$ Minggu **21,0 porsi**). Artinya, 1 angka rata-rata untuk semua hari akan salah besar.
  - Pola **bulanan lemah/indikatif** ($\pm 5\text{–}13\%$, karena hanya $\pm 2$ tahun data).

**Rumus di balik Peramalan:**
1. **Statistik Deskriptif & Kemencengan (*Skewness*):**
   $$\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i, \qquad s = \sqrt{\frac{1}{n-1}\sum_{i=1}^{n}(x_i - \bar{x})^2}, \qquad \text{CV} = \frac{s}{\bar{x}}, \qquad \text{IQR} = Q_3 - Q_1$$
2. **Uji Normalitas Shapiro-Wilk ($W$)** & **Uji Non-Parametrik Kruskal-Wallis:**
   $$H = \frac{12}{N(N+1)}\sum_{j=1}^{k}\frac{R_j^2}{n_j} - 3(N+1), \qquad \varepsilon^2 = \max\!\left(0,\ \frac{H - k + 1}{N - k}\right)$$
3. **Indeks Musiman Bulanan (terkoreksi efek hari):**
   $$r_t = \frac{d_t}{\bar{d}_{h(t)}}, \qquad I_m = \frac{\text{rata-rata } r_t \text{ pada bulan } m}{\text{rata-rata keseluruhan } r_t}$$
4. **3 Metode Peramalan (dievaluasi *rolling-origin*):**
   - *Naif musiman:* rata-rata hari yang sama pada 4 minggu terakhir.
   - *Rata-rata hari $\times$ indeks bulan:* $\hat{d}_t = \bar{d}_{h(t)} \cdot I_{m(t)}$.
   - *Holt-Winters Aditif* (`seasonal_periods=7`, `trend=None`).
   - Penyesuaian event manual: $\hat{d}_{\text{akhir},t} = \hat{d}_t \times f_{\text{event}}$.
5. **Metrik Akurasi Peramalan:**
   $$\text{MAE} = \frac{1}{n}\sum |y_t - \hat{y}_t|, \qquad \text{RMSE} = \sqrt{\frac{1}{n}\sum (y_t - \hat{y}_t)^2}, \qquad \text{sMAPE} = \frac{100\%}{n}\sum \frac{2|y_t - \hat{y}_t|}{|y_t| + |\hat{y}_t|}$$
   *(Dipakai **sMAPE**, bukan MAPE biasa, karena ada hari dengan permintaan $0$).*

---

### Page 4 — Pengadaan / Perencanaan Pengadaan (`views/pengadaan.py` — Halaman Inti)

**Yang dijelaskan saat presentasi:**
- Halaman utama pengambil keputusan pembelian. Mendukung **2 mode**:
  - **Mode Data** (Ayam, Domba, Steak, Koefte, Daging Total) $\rightarrow$ parameter dihitung langsung dari 760 hari data.
  - **Mode Manual** (661 produk FoodKeeper lain) $\rightarrow$ pengguna isi `mean_kg_hari` dan `CV` (default $0{,}30$ dari variasi daging dataset restoran; $s = \text{CV} \times \text{mean}$), selalu berlabel **"Berbasis asumsi pengguna"**.
- Menampilkan 4 angka kunci (*Saran jumlah beli*, *Stok saat ini*, *Batas pesan ulang / ROP*, *Batas anti basi / $S_{\text{cap}}$*), tombol **Buat Pesanan**, serta 3 expander (pengaturan, jadwal mingguan & kalender bulanan, dan analisis Newsvendor + rumus LaTeX).

**Rumus di balik Pengadaan:**
1. **Safety Stock — Pendekatan Normal (termasuk variasi *lead time* $s_L$):**
   $$SS_{\text{norm}} = z \sqrt{L\,s_h^2 + \bar{d}_h^2\,s_L^2}, \qquad z = \Phi^{-1}(\text{tingkat layanan})$$
   *(Jika $s_L = 0$, menyederhana menjadi $SS = z\,s_h\sqrt{L}$; untuk layanan 95%, $z = 1{,}645$).*
2. **Safety Stock — Kuantil Empiris (Non-Parametrik, tanpa asumsi normal):**
   $$SS_{\text{emp}} = \max\bigl(0,\ Q_{\alpha}(r) - 1\bigr) \cdot \bar{d}_h \sqrt{L}, \qquad r_t = \frac{d_t}{\bar{d}_{h(t)}}$$
3. **Reorder Point (Titik Pesan Ulang):**
   $$\text{ROP}_h = \bar{d}_h L + SS$$
4. **Target Stok *Periodic Review* ($S$) & Batas Masa Simpan ($S_{\text{cap}}$):**
   $$S = \sum_{t=1}^{L+R} \hat{d}_t + z\,s_h\sqrt{L+R}, \qquad S_{\text{cap}} = \sum_{t=1}^{m} \hat{d}_t$$
   *(dengan $R$ = jarak cek stok, $m$ = masa simpan konservatif batas bawah FoodKeeper).*
5. **Jumlah Pesan ($q$):**
   $$q = \max\Bigl(0,\ \min(S, S_{\text{cap}}) - I - I_{\text{pipeline}}\Bigr)$$
   *Aturan peringatan:* jika $S > S_{\text{cap}}$, aplikasi membatasi pesanan di $S_{\text{cap}}$ dan menghitung **tingkat layanan efektif** $\Phi\!\left(\frac{S_{\text{cap}} - \mu_{L+R}}{\sigma_{L+R}}\right)$.
6. **Model Newsvendor (Satu Periode Perishable):**
   $$CR = \frac{C_u}{C_u + C_o}, \qquad Q^* = \bar{d}_h + z_{CR}\,s_h$$
   *(menyeimbangkan biaya kurang stok $C_u$ terhadap biaya barang busuk $C_o$).*

**Contoh Hitungan Nyata untuk Slide (Ayam, Hari Sabtu, Kulkas, $L=1$, Layanan 95%):**
- Rata-rata Sabtu $\bar{d}_{\text{Sabtu}} = 9{,}3$ kg, simpangan baku $s_{\text{Sabtu}} = 2{,}4$ kg, $z = 1{,}645$.
- $SS = 1{,}645 \times 2{,}4 \times \sqrt{1} \approx \mathbf{4{,}0\text{ kg}}$.
- $\text{ROP} = (9{,}3 \times 1) + 4{,}0 = \mathbf{13{,}3\text{ kg}}$.
- Karena masa simpan konservatif ayam di kulkas hanya **1 hari**, tidak ada ruang menimbun ayam segar $\rightarrow$ harus kirim harian atau simpan cadangan lonjakan di **Freezer** (tahan 9 bulan).

---

### Page 5 — Evaluasi / Simulasi Kebijakan (`views/simulasi.py`)

**Yang dijelaskan saat presentasi:**
- Membuktikan secara kuantitatif *trade-off* antara ketersediaan stok dan bahan terbuang dengan membandingkan **3 kebijakan** pada konsumsi **FEFO**:
  - **Kebijakan A (Naif):** pesan sebesar rata-rata harian tetap.
  - **Kebijakan B:** ROP + Safety Stock *tanpa* batas masa simpan.
  - **Kebijakan C (Usulan):** ROP + Safety Stock + **Batas Masa Simpan ($S_{\text{cap}}$)**.
- Bisa dijalankan sebagai **Backtest** (data nyata 760 hari) maupun **Monte Carlo** ($\ge 1.000$ hari, *seed* tetap = 42 agar hasil konsisten/reproducible).

**Rumus di balik Evaluasi & Simulasi:**
1. **Cycle Service Level (Tingkat Layanan) & Fill Rate:**
   $$\text{CSL} = 1 - \frac{\text{Hari Stockout}}{N_{\text{hari}}}, \qquad \text{Fill Rate} = \frac{\sum_{t=1}^{N} \min(D_t,\ \text{Stok}_t)}{\sum_{t=1}^{N} D_t}$$
2. **Total Biaya Risiko:**
   $$\text{Total Biaya} = C_u \sum_{t=1}^{N}\max(0,\ D_t - \text{Stok}_t) + C_o \sum_{t=1}^{N}\text{Terbuang}_t$$
3. **Interval Kepercayaan Skor Wilson 95%** (untuk % hari kehabisan stok $\hat{p} = x/n$, $z = 1{,}96$):
   $$\text{CI}_{95\%} = \frac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}$$

---

### Page 6 — Tentang (`views/tentang.py`)

**Yang dijelaskan saat presentasi:**
- Halaman profil resmi aplikasi: menampilkan foto dan identitas **Dosen Pembimbing** (*Dr. Muh. Asriadi AM, S.Pd., M.Pd.*), **4 anggota Tim Pengembang** beserta foto dan NIM, ringkasan sistem, serta sitasi resmi dataset (**Mendeley Data CC BY 4.0** dan **USDA FoodKeeper**).

---

## Halaman Pendukung (Diakses via Tautan Cepat)

### A. Prediksi Masa Simpan (`views/prediksi.py`)
Menampilkan kurva bertahan hidup per bahan beserta rumus dan tabel substitusi angka:
- **CDF Distribusi Seragam Kontinu** pada rentang $[a_{\min}, b_{\max}]$:
  $$F(t) = \text{clip}\!\left(\frac{t - a_{\min}}{b_{\max} - a_{\min}},\ 0,\ 1\right), \qquad S(t) = 1 - F(t)$$
- **Probabilitas Bersyarat** melewati masa simpan dalam $h \in \{1, 3, 5, 7\}$ hari mengingat masih bertahan di umur $a$:
  $$P(a < T \le a + h \mid T > a) = \frac{F(a+h) - F(a)}{1 - F(a)}$$
  *(Contoh Yogurt Kulkas 7–14 hari, umur 9 hari $\rightarrow$ sisa rentang 5 hari $\Rightarrow$ $h=1$: $1/5=20\%$, $h=3$: $3/5=60\%$, $h=5$: $5/5=100\%$).*
- **Estimator Kaplan-Meier & Bootstrap CI 95%** (aktif bila data historis pembusukan $\ge 10$ kejadian):
  $$\hat{S}(t) = \prod_{i:\, t_i \le t}\left(1 - \frac{d_i}{n_i}\right), \qquad \hat{P}(t_0 < T \le t_0 + h \mid T > t_0) = 1 - \frac{\hat{S}(t_0 + h)}{\hat{S}(t_0)}$$

### B. Analisis Statistik (`views/statistik.py`)
- **Deskriptif FoodKeeper:** Rata-rata, Median, Modus, $Q_1, Q_3, \text{IQR}$, Varians, Simpangan Baku, Skewness, dan Uji Shapiro-Wilk.
- **Per Kategori:** Proporsi bahan Kritis / laju pembusukan dengan **CI Wilson 95%**.
- **Uji Hipotesis Lokasi Simpan:** **Kruskal-Wallis** (Suhu Ruang vs Kulkas vs Freezer) dan **Wilcoxon Berpasangan** ($W$, Kulkas vs Freezer pada produk yang sama).
- **Analisis Survival (jika data pembusukan tersedia):** Kurva **Kaplan-Meier**, **Uji Log-Rank** ($\chi^2$), dan **Regresi Cox Proportional Hazards**:
  $$h(t \mid \mathbf{X}) = h_0(t)\exp(\beta_1 X_1 + \dots + \beta_p X_p), \qquad \text{HR}_j = e^{\beta_j}$$

### C. Pemasok (`views/pemasok.py`), Dataset (`views/dataset.py`), & Laporan (`views/laporan.py`)
- **Pemasok:** CRUD pemasok (*lead time* rata-rata $L$, simpangan baku $s_L$, keandalan, harga/kg, MOQ) dan riwayat pesanan.
- **Dataset:** Unggah CSV permintaan harian (otomatis mengubah Mode Manual $\to$ Mode Data), ubah pemetaan `ITEM_KE_PRODUK_ID` & `GRAM_PER_PORSI`, serta referensi FoodKeeper.
- **Laporan:** Ekspor **CSV Rencana Pengadaan**, **CSV Inventaris FEFO**, **CSV Statistik Masa Simpan**, dan **PDF Laporan Lengkap**.

---

## Panduan Singkat Tanya-Jawab Dosen (Cheat Sheet)

| Pertanyaan yang Sering Ditanyakan | Jawaban Singkat & Tepat |
|---|---|
| **Kenapa ada Safety Stock Normal DAN Kuantil Empiris?** | Karena hasil uji **Shapiro-Wilk** menunjukkan data permintaan **tidak normal** ($p < 0{,}05$). Skor-$z$ Normal hanya pendekatan, sehingga kami tampilkan berdampingan dengan **Kuantil Empiris** non-parametrik. |
| **Kenapa ROP dihitung per hari-dalam-minggu, bukan 1 angka?** | Uji **Kruskal-Wallis** membuktikan perbedaan antar hari sangat signifikan ($p \approx 10^{-61}$; Sabtu $\approx 2{,}2\times$ Minggu). Satu angka tunggal akan menyebabkan stok menumpuk di Minggu dan kehabisan di Sabtu. |
| **Kenapa memakai FEFO, bukan FIFO?** | Bahan pangan punya masa simpan dan tanggal kemasan yang berbeda-beda; **FEFO** (*First-Expired, First-Out*) mengeluarkan bahan dengan sisa hari terkecil lebih dulu agar *waste* minimum. |
| **Kenapa tidak pakai Machine Learning untuk masa simpan?** | Dataset USDA FoodKeeper hanya menyediakan rentang panduan (min–maks), bukan pengamatan pembusukan individual berlabel target, sehingga pendekatan analitik (Distribusi Seragam & Survival) lebih dapat dipertanggungjawabkan secara statistik. |
| **Bagaimana kalau dipakai di restoran Indonesia (ada Ramadan/Lebaran)?** | Data Mendeley (Jerman, 2013–2015) dipakai untuk mendemonstrasikan metodologi. Untuk konteks Indonesia, aplikasi menyediakan **Faktor Acara/Event Manual** di halaman Peramalan dan **unggah CSV baru** di halaman Dataset agar seluruh parameter otomatis terhitung ulang. |
