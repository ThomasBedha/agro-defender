# PRD — AGRO DEFENDER

Game Tower Defense Bertema Pertanian untuk Melindungi Sawah dari Serangan Hama
Berbasis Grafika Komputer (Pycairo)

## 1. Ringkasan Produk

AGRO DEFENDER = game tower defense 2D web single-player. Pemain jadi petani yang melindungi petak sawah dari 4 hama padi utama selama 1 musim tanam (8 gelombang). Pemain membangun "menara" berupa metode Pengendalian Hama Terpadu (PHT) memakai Poin Tani terbatas, lalu dinilai hasil panennya.

Seluruh visual dirender **Pycairo** di sisi server, dikirim sebagai JPEG ke Canvas peramban lewat WebSocket. Konsep grafika komputer (Scene Graph, Procedural Modeling, Transformasi 2D, Path/Bezier, Clipping/Masking/Compositing, Color Blending) jadi inti pembentukan dan render objek — bukan sekadar hiasan.

## 2. Latar Belakang & Masalah

- Padi = komoditas pangan utama Indonesia. Luas panen 2024 ~10,05 juta ha (BPS).
- Serangan OPT padi MT 2022/2023 total 106.092,80 ha: penggerek batang 35.287,26 ha, tikus 27.918,17 ha, kresek 22.630 ha, wereng cokelat 6.068,21 ha (Kementan).
- PHT sulit dipahami karena hubungan sebab-akibat tak terlihat langsung (contoh: insektisida berlebih matikan musuh alami → ledakan wereng).

**Masalah:** minim media edukasi interaktif berbasis data nyata yang menjelaskan hama padi + PHT lewat visual terstruktur.

## 3. Tujuan

1. Game web edukatif tentang hama padi & PHT.
2. Data nyata (luas serangan OPT, produktivitas, iklim) → parameter game (peluang musuh, kesulitan, hasil panen).
3. Terapkan Scene Graph, Procedural Modeling, transformasi 2D, path, clipping/masking/compositing, color blending dalam satu aplikasi.
4. Pycairo sebagai mesin render utama seluruh objek.

## 4. Target Pengguna

Pelajar SMK pertanian, mahasiswa, penyuluh, petani muda, umum. Prioritas: edukasi pengenalan OPT + cara kendali.

## 5. Ruang Lingkup

**In scope**
- Single player, 2D top-down, 1 musim = 8 gelombang, 1 peta (12×7 petak).
- 4 musuh OPT: penggerek batang, tikus, wereng cokelat, kresek.
- 3 menara PHT (MVP): Rumah Burung Hantu, Lampu Perangkap, Penyemprot Pestisida.
- Render server-side Pycairo + WebSocket JPEG.

**Out of scope (MVP)**
- Upgrade/jual menara, kartu info OPT (Buku Saku), pilih kecamatan, data BMKG realtime, pipeline pandas, multiplayer, mobile.

## 6. Kebutuhan Fungsional

| ID | Kebutuhan |
|---|---|
| FR1 | Pemain klik petak kosong → bangun menara jenis terpilih, Poin Tani berkurang |
| FR2 | Pilih jenis menara (klik panel / tombol 1–3) |
| FR3 | Sistem spawn gelombang musuh sesuai fase tumbuh + data OPT |
| FR4 | Menara otomatis cari target dalam jangkauan, tembak, kasih damage |
| FR5 | Musuh susuri jalur → tiba di petak → kurangi kesehatan sawah |
| FR6 | Poin Tani bertambah per musuh dikalahkan + bonus akhir gelombang |
| FR7 | Hitung hasil panen akhir + rating bintang (3/2/1) |
| FR8 | Jeda (P), kecepatan 1x/2x (F), mulai gelombang (Space) |
| FR9 | Ringkasan hasil di akhir musim (hasil ton/ha, % potensi, bintang, rincian kehilangan per OPT) |

## 7. Kebutuhan Non-Fungsional

| ID | Kebutuhan | Target |
|---|---|---|
| NFR1 | Waktu render+encode 1 frame | ≤ 40 ms |
| NFR2 | Laju frame saat gelombang aktif | ≥ 8 fps (tick 125 ms) |
| NFR3 | Frame saat idle/jeda | 0 (event-driven) |
| NFR4 | Latensi input → frame terkirim | < 150 ms (lokal) |
| NFR5 | Resolusi render | 960×540 |
| NFR6 | Platform | desktop modern (Chrome/Firefox/Edge), tanpa install |
| NFR7 | Param data | bisa diubah lewat `config.json` tanpa ubah kode |
| NFR8 | Deterministis | seed sama → gambar identik |

## 8. Kebutuhan Grafika Komputer (wajib RTM)

| Teknik | Penerapan |
|---|---|
| Hierarchical Modeling / Scene Graph | Node tree 4 layer (Latar, Sawah, Entitas, HUD). Kepala menara = anak Menara (rotasi kepala tak gerakkan badan). Sayap = anak Ngengat. M_world = M_parent · M_local |
| Procedural Modeling | L-system `X→F[+X][-X]FX` (padi), sayap dicermin scale(-1,1), ekor tikus Bezier sinus, gugus spora noise, jalur Catmull-Rom→Bezier. Variasi via seed |
| Transformasi 2D | Rotasi kepala `atan2`, scaling padi ikut growth, scaling sayap |
| Path & complex shapes | Daun/malai/sayap/ekor/jalur/rounded rect |
| Clipping, masking, compositing | Cache layer statis `set_source_surface`, HP bar, batas petak |
| Color blending | Interpolasi warna padi hijau→emas per fase; ADD/MULTIPLY untuk efek |

## 9. Data & Sumber

| Data | Sumber | Dipakai untuk |
|---|---|---|
| Luas serangan OPT MT 2022/2023 | Direktorat Perlindungan Tanaman Pangan, Kementan | Bobot peluang musuh (penggerek 38,4%, tikus 30,4%, kresek 24,6%, wereng 6,6%) |
| Produktivitas 5,29 ton/ha GKG | BPS | Hasil panen potensial Y₀ |
| Kehilangan hasil 31,68 kg/ha per 1% sundep | Baehaki (2013) | Rumus kehilangan penggerek |
| Curah hujan bulanan | BMKG | Faktor cuaca pengali jumlah musuh (0,7–1,5) |

**Asumsi desain** (bukan data nyata): kecepatan/HP/harga/cooldown musuh & menara, koefisien kerugian tikus/wereng/kresek = 1% Y₀.

Rumus:
- Bobot `w_i = A_i / ΣA_j`
- Hasil `Y = Y₀ − Σ c_i·d_i`
- Faktor cuaca `f = clamp(CH/CH̄, 0.7, 1.5)`

## 10. Mekanik Gameplay

**Menara (MVP)**

| Menara | PHT | Efektif | Mekanik |
|---|---|---|---|
| Rumah Burung Hantu | Musuh alami | Tikus | range jauh, damage kuat, cooldown lama |
| Lampu Perangkap | Perangkap | Penggerek (udara) | damage kecil, tembak cepat |
| Penyemprot Pestisida | Pestisida bijak | Semua | area besar, mahal |

**Musuh**

| Musuh | Tipe | Sifat |
|---|---|---|
| Tikus | darat | HP tinggi, lambat |
| Penggerek | udara | cepat, HP rendah |
| Wereng | udara | kawanan, HP kecil |
| Kresek | udara | spora |

**Gelombang** 8 gelombang → fase: vegetatif awal → vegetatif akhir → generatif → pemasakan → menjelang panen.

**Ekonomi**: Poin Tani = modal awal + kill + bonus gelombang. Menara PHT murah, pestisida mahal.

**Penilaian**: bintang dari % hasil panen vs potensi. 3★ ≥90%, 2★ ≥70%, 1★ ≥50%.

## 11. Layar

1. **Bermain** (960×540): bilah atas (Poin Tani, gelombang, fase, cuaca, HP), area sawah 12×7, panel menara kanan 240px, bilah bawah (progress + tombol).
2. **Hasil Panen**: overlay hasil, bintang, rincian kehilangan per OPT.

## 12. Arsitektur

- **Server (Python 3.11)**: FastAPI + WebSocket, Pygame headless (clock/vector/tabrak), **Pycairo render**, Pillow encode JPEG.
- **Client**: HTML5 Canvas + JS, terima frame, kirim input.
- **Render event-driven**: frame hanya saat (1) tick simulasi 125 ms saat gelombang aktif, (2) aksi pemain, (3) event diskret. Idle = no render.
- **Cache statis**: lahan/pematang dirender sekali, disalin `set_source_surface`.
- **1 sesi = 1 task asyncio**, batas sesi bersamaan.

## 13. Kriteria Keberhasilan

- 8 gelombang selesai tanpa crash.
- Render+encode ≤ 40 ms/frame (terukur: **20,7 ms** ✓).
- ≥ 8 fps saat gelombang aktif.
- Seed sama → gambar identik.
- Anak ikut induk (rotasi kepala tidak gerakkan badan).
- Bobot musuh total 100%.

## 14. Risiko & Mitigasi

| Risiko | Mitigasi |
|---|---|
| Render server lambat saat banyak sesi | cache statis, event-driven, batas sesi |
| Latensi jaringan | render on-demand, JPEG q70 (~45KB/frame) |
| Balancing terlalu mudah/susah | param di `config.json`, mudah diubah |
| Data per kecamatan tak lengkap | pakai 1 peta, data agregat nasional dulu |

## 15. Milestone

M0 Hello frame → M1 Scene graph → M2 Procedural → M3 Engine inti → M4 event loop+input → M5 gameplay penuh → M6 HUD.
