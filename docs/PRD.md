# PRD — AGRO DEFENDER

Game Tower Defense Edukatif Bertema Hama Padi
Tugas Besar Grafika Komputer, Universitas Sriwijaya

## 1. Ringkasan

AGRO DEFENDER adalah game tower defense 2D berbasis web untuk satu pemain. Pemain berperan sebagai petani yang menjaga sawah dari hama dan penyakit padi. Tiga level dimainkan berurutan, tiap level tiga gelombang, dengan cuaca yang makin berat.

Tower dalam game ini adalah **metode Pengendalian Hama Terpadu (PHT)**: Rumah Burung Hantu, Lampu Perangkap, dan Penyemprot Pestisida. Semua dibeli dengan Poin Tani.

Seluruh gambar dirender **Pycairo di server**, dikirim sebagai JPEG ke `<canvas>` lewat WebSocket. Klien hanya menggambar hasil render dan mengirim input.

## 2. Masalah yang Diangkat

Padi adalah komoditas pangan utama Indonesia (luas panen 2024 sekitar 10,05 juta ha, BPS). Serangan organisme pengganggu tanaman (OPT) padi pada MT 2022/2023 mencapai 106.092,80 ha, dengan penggerek batang 35.287,26 ha, tikus 27.918,17 ha, kresek 22.630 ha, dan wereng cokelat 6.068,21 ha.

Prinsip PHT sulit dipahami karena sebab-akibatnya tidak terlihat langsung. Contohnya insektisida berlebihan mematikan musuh alami sehingga wereng justru meledak.

**Rumusan masalah:** belum ada media edukasi interaktif berbasis data nyata yang menjelaskan hama padi dan penerapan PHT sekaligus.

## 3. Tujuan

1. Game web edukatif tentang hama padi dan PHT.
2. Data nyata diubah menjadi parameter permainan (peluang hama, kesulitan, hasil panen).
3. Menerapkan Scene Graph, Procedural Modeling, transformasi 2D, path, clipping/masking/compositing, dan color blending dalam satu aplikasi.
4. Menjadikan Pycairo satu-satunya mesin render objek permainan.

## 4. Target Pengguna

Pelajar SMK pertanian, mahasiswa, penyuluh, petani muda, dan masyarakat umum. Prioritasnya pengenalan OPT beserta cara pengendaliannya.

## 5. Ruang Lingkup

**Termasuk**
- Satu pemain, tampilan 2D top-down, satu peta sawah 12×7 petak.
- 3 level, masing-masing 3 gelombang. Total 9 gelombang.
- 6 jenis hama/penyakit: tikus, penggerek batang, wereng cokelat, kresek, keong mas, blas.
- 3 menara PHT.
- Kartu edukasi otomatis saat hama baru muncul, ditambah Buku Hama yang bisa dibuka kapan saja.
- Halaman Cara Bermain dan daftar sumber data.
- Render server Pycairo, kirim JPEG lewat WebSocket.
- Efek suara disintesis di peramban dengan Web Audio (tanpa file audio).

**Tidak termasuk**
- Upgrade atau penjualan menara.
- Multiplayer.
- Data cuaca realtime dari BMKG.
- Versi mobile dengan kontrol sentuh khusus.

## 6. Kebutuhan Fungsional

| ID | Kebutuhan |
|---|---|
| FR1 | Klik petak kosong membangun menara terpilih, Poin Tani berkurang |
| FR2 | Pilih menara lewat klik atau tombol 1–3 |
| FR3 | Gelombang muncul sesuai fase tumbuh; level menambah hama baru dan pengali cuaca |
| FR4 | Menara mencari target dalam jangkauan lalu menembak; menara darat tidak bisa menyerang hama terbang |
| FR5 | Hama menyusuri jalur; yang sampai ujung mengurangi kesehatan padi sesuai statistiknya |
| FR6 | Poin Tani bertambah dari hama yang kalah dan bonus akhir gelombang |
| FR7 | Hasil panen dan bintang (3/2/1) dihitung saat level selesai |
| FR8 | Jeda (P), kecepatan 1×/2× (F), mulai gelombang (Space), ulang level (R) |
| FR9 | Ringkasan hasil: ton/ha, rincian kehilangan per hama, bintang |
| FR10 | Kartu hama muncul otomatis sekali per hama per level, berisi asal, penyebab, cara mengatasi, catatan |
| FR11 | Panel samping: Cara Bermain, Buku Hama, Sumber Data, kredit tim |
| FR12 | Pemilih level dan tombol nyalakan/matikan suara |

## 7. Kebutuhan Non-Fungsional

| ID | Kebutuhan | Target |
|---|---|---|
| NFR1 | Render + encode 1 frame | ≤ 40 ms (terukur 5–11 ms) |
| NFR2 | Laju frame saat gelombang aktif | dibatasi 24 fps |
| NFR3 | Frame saat idle atau jeda | hanya saat ada aksi (event-driven) |
| NFR4 | Resolusi render | 960×540 |
| NFR5 | Platform | desktop Chrome/Firefox/Edge, tanpa instalasi |
| NFR6 | Parameter | bisa diubah lewat `config.json` tanpa mengubah kode |
| NFR7 | Gaya kode | nama variabel dan fungsi ≤ 20 karakter, sesuai bahan ajar semester 3 |

## 8. Kebutuhan Grafika Komputer

| Teknik | Penerapan |
|---|---|
| Scene Graph | Pohon node berlapis (Latar, Sawah, Entitas, HUD). Kepala menara adalah anak dari badan menara, jadi rotasi kepala tidak menggeser badan |
| Procedural Modeling | L-system padi `X→F[+X][-X]FX`, sayap cermin `scale(-1,1)`, ekor tikus dengan kurva Bezier, gugus spora, jalur Catmull-Rom ke Bezier; variasi memakai seed. Bentuk keong mas dan blas juga dibangkitkan, bukan gambar tempelan |
| Transformasi 2D | Rotasi kepala memakai `atan2`, skala padi mengikuti fase tumbuh, skala sayap |
| Path dan bentuk kompleks | Daun, malai, sayap, ekor, jalur, rounded rect, cangkang spiral keong, belah ketupat blas |
| Clipping, masking, compositing | Cache lapisan statis dengan `set_source_surface`, bar HP, batas petak |
| Color blending | Interpolasi warna padi hijau ke emas antar fase, blend ADD/MULTIPLY untuk efek tembakan |

Kontribusi tiap anggota:

| Anggota | Fokus |
|---|---|
| Thomas Bedha Rosario Supriyadi (252410103012) | Mesin permainan, sistem gelombang, ekonomi, dan balancing |
| Fuad Nur Fahmi (252410103059) | Renderer Pycairo, procedural modeling, dan Scene Graph |
| Firdaus Ramadhan (252410103088) | Panel edukasi web, kartu hama, dan data sumber |
| Muhammad Rizky (252410103047) | Pengujian, simulasi balancing, dokumentasi, dan audio |

(Isi kolom fokus silakan disesuaikan dengan pembagian kerja yang sebenarnya.)

## 9. Data dan Sumber

| Data | Sumber | Dipakai untuk |
|---|---|---|
| Luas serangan OPT padi MT 2022/2023 | Direktorat Perlindungan Tanaman Pangan, Kementan | Bobot peluang hama: penggerek 38,4%, tikus 30,4%, kresek 24,6%, wereng 6,6% |
| Produktivitas 5,29 ton/ha GKG | BPS | Hasil panen potensial |
| Kehilangan hasil penggerek | Baehaki (2013) | Dasar kerugian penggerek |
| Pengendalian tikus berbasis ekologi | Singleton dkk. (2010) | Dasar perilaku dan penanganan tikus |
| Pola ledakan wereng cokelat | Jurnal Entomologi Indonesia (2023) | Dasar perilaku wereng dan ambang kendali |
| Dasar PHT dan siklus hama | Buku ajar PHT, Universitas Sriwijaya (2024) | Rujukan kartu hama |

Daftar lengkap beserta tautan ada di `client/data/sources.json` dan ditampilkan di tab **Sumber**.

**Asumsi desain (bukan data nyata):** kecepatan, HP, harga menara, cooldown, dan koefisien kerugian tiap hama.

Rumus:
- Bobot hama `w_i = A_i / ΣA_j`
- Hasil `Y = Y₀ × (sisa padi / 100)`
- Jumlah hama per gelombang `n × faktor cuaca`, dibulatkan

## 10. Mekanisme Permainan

### Menara

| Menara | Biaya | Jangkauan | Damage | Cooldown | Sasaran |
|---|---|---|---|---|---|
| Rumah Burung Hantu | 45 | 150 | 26 | 1,4 s | hama darat saja |
| Lampu Perangkap | 35 | 110 | 9 | 0,5 s | semua, cepat |
| Penyemprot Pestisida | 70 | 130 | 18 | 1,1 s | semua, kuat |

### Hama

| Hama | Tipe | HP | Kecepatan | Kerusakan | Perilaku |
|---|---|---|---|---|---|
| Tikus sawah | darat | 60 | 26 | 10 | lambat, HP tinggi |
| Penggerek batang | terbang | 22 | 55 | 6 | cepat, HP rendah |
| Wereng cokelat | terbang | 14 | 40 | 4 | kawanan, HP kecil |
| Kresek (HDB) | terbang | 30 | 34 | 5 | menyebar seperti spora |
| Keong mas | darat | 95 | 17 | 14 | sangat lambat, HP besar |
| Blas | terbang | 40 | 46 | 8 | cepat, muncul di level 3 |

### Level

| Level | Nama | Poin awal | Cuaca | Hama baru |
|---|---|---|---|---|
| 1 | Serangan Awal Padi Muda | 140 | ×1,0 | — |
| 2 | Serangan Keong Mas | 120 | ×1,1 | Keong mas |
| 3 | Menjelang Panen | 110 | ×1,2 | Blas |

Fase tumbuh tiap level mengikuti urutan vegetatif, generatif, pemasakan, lalu menjelang panen.

### Penilaian

Bintang dihitung dari sisa kesehatan padi: 3★ bila ≥90%, 2★ bila ≥65%, 1★ bila masih di atas 0.

## 11. Layar

1. **Menu Utama:** foto latar sawah, judul game, dan tombol **MULAI** besar.
2. **Peta Level:** jalur melengkung antar tiga bunderan level. Tiap bunderan memuat nomor, nama level, pengali cuaca, bintang yang sudah didapat, plus tombol **Kembali**.
2. **Hasil Panen:** overlay hasil, bintang, dan rincian kehilangan per hama. Klik melanjutkan ke level berikutnya, mengulang level, atau kembali ke menu.
3. **Panel samping web:** Cara Bermain (termasuk arti "Cuaca ×1,0"), Buku Hama, Sumber Data, dan kredit tim.
4. **Kartu Hama:** modal yang muncul otomatis saat hama baru pertama kali muncul di suatu level.

## 11a. Audio

- Efek suara dan musik latar diputar di peramban memakai Web Audio.
- Template konfigurasi ada di `client/assets/audio/audio-config.js`. Isi path untuk musik latar, suara tiap menara (burung hantu, lampu, pestisida), dan efek antarmuka. Petunjuk lengkap di `client/assets/audio/README.md`.
- Slot yang dibiarkan kosong otomatis memakai suara sintesis, jadi game tetap berbunyi tanpa file asli.
- Server mengirim paket `shots` berisi jumlah tembakan per jenis menara agar klien memutar suara menara yang tepat.
- Tombol **Suara: nyala/mati** menyimpan pilihan di `localStorage`.

## 12. Arsitektur

- **Server (Python 3.11):** FastAPI dan WebSocket, **Pycairo** sebagai renderer, Pillow untuk encode JPEG. Port default 8001.
- **Klien:** HTML5 Canvas, JavaScript, Web Audio untuk efek suara.
- **Loop:** simulasi 60 tick per detik selama gelombang aktif, frame dikirim paling banyak 24 per detik, encode JPEG dijalankan di thread terpisah.
- **Cache statis:** latar sawah dirender sekali lalu disalin dengan `set_source_surface`.
- **Event:** server mengirim pesan JSON `level`, `level_start`, `pest`, `build`, `shots`, `leak`, dan `level_done` di samping frame biner.

## 13. Kriteria Keberhasilan

- 3 level selesai tanpa crash, baik lewat bot maupun permainan manual.
- Render dan encode di bawah 40 ms per frame.
- Pemain yang membangun empat menara bisa menang dengan sisa padi sekitar 60% di level 2.
- Pemain yang hanya membangun tiga menara umumnya kalah di level 3, sehingga level terasa menantang.
- Seed sama menghasilkan gambar identik.
- Bobot hama berjumlah 100%.
- Setiap hama punya kartu penjelasan lengkap dan sumbernya tercantum.

## 14. Risiko dan Mitigasi

| Risiko | Mitigasi |
|---|---|
| Render server lambat saat banyak sesi | cache latar, event-driven, batas sesi |
| Latensi jaringan | JPEG kualitas 70 (sekitar 45 KB/frame), 24 fps |
| Balancing terlalu mudah atau terlalu sulit | seluruh parameter di `config.json`; diuji dengan simulasi bot |
| Data per kecamatan tidak lengkap | memakai satu peta dan data agregat nasional |

## 15. Milestone

M0 frame pertama → M1 Scene Graph → M2 Procedural Modeling → M3 mesin inti → M4 loop dan input → M5 permainan penuh → M6 HUD → M7 tiga level, kartu hama, panel edukasi, suara, dan dokumentasi.
