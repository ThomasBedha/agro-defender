# Audio Agro Defender

Folder ini untuk file suara dan musik. Tidak ada file biner di repo, jadi
semua suara saat ini berasal dari sintesis Web Audio di `client/audio.js`.

## Cara memasang file sendiri

1. Buat subfolder `music/` dan `towers/` di sini.
2. Taruh file audio, format yang aman untuk peramban: `.mp3` atau `.ogg`.
3. Buka `audio-config.js` dan isi path-nya, contoh:

```js
window.AUDIO = {
  music: { src: "/static/assets/audio/music/bgm.mp3", volume: 0.35, loop: true },
  towers: {
    burung_hantu: "/static/assets/audio/towers/owl.mp3",
    lampu: "/static/assets/audio/towers/lamp.mp3",
    pestisida: "/static/assets/audio/towers/spray.mp3",
  },
  ui: {
    click: "/static/assets/audio/ui/click.mp3",
    build: "/static/assets/audio/ui/build.mp3",
    pest: "/static/assets/audio/ui/pest.mp3",
    leak: "/static/assets/audio/ui/leak.mp3",
    win: "/static/assets/audio/ui/win.mp3",
    lose: "/static/assets/audio/ui/lose.mp3",
  },
};
```

4. Muat ulang halaman. File yang tidak ada otomatis diganti suara sintesis.

## Rekomendasi file

| Slot | Isi | Durasi |
|---|---|---|
| `music.src` | musik latar sawah, ritmis pelan | 60–120 detik, loop |
| `towers.burung_hantu` | hoot burung hantu pendek | 0,3–0,8 s |
| `towers.lampu` | letupan listrik kecil | 0,15–0,4 s |
| `towers.pestisida` | semprotan halus | 0,3–0,7 s |
| `ui.click` | klik papan | < 0,2 s |
| `ui.build` | hentakan kayu | 0,4–0,8 s |
| `ui.pest` | notifikasi lembut | 0,4–1 s |
| `ui.leak` | nada turun | 0,3–0,6 s |
| `ui.win` | nada naik 3 titi | 1–2 s |
| `ui.lose` | nada turun panjang | 1–2 s |

## Catatan

- Aturan autoplay peramban: audio baru berbunyi setelah pengguna klik pertama.
  Klik "MULAI" di menu sudah memenuhi syarat itu.
- Tombol `Suara: nyala/mati` di atas kanvas menyimpan pilihan di `localStorage`.
- Sumber bebas royalti: Freesound (filter CC0), Pixabay SFX, OpenGameArt.
  Catat lisensi tiap file di file ini kalau memakai aset pihak ketiga.
