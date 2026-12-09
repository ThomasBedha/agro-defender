// Template audio Agro Defender.
// Isi path di bawah kalau kamu punya file suara sendiri.
// Kosongkan (null) kalau ingin memakai suara sintesis bawaan.
//
// Taruh file di folder ini juga, misalnya:
//   client/assets/audio/music/bgm.mp3
//   client/assets/audio/towers/lampu.mp3
// Lalu tulis path-nya seperti "/static/assets/audio/music/bgm.mp3".

window.AUDIO = {
  music: {
    src: "/static/assets/audio/music/music.mp3",          /// contoh: "/static/assets/audio/music/bgm.mp3"
    volume: 0.35,       // 0 - 1
    loop: true,
  },
  towers: {
    // suara saat menara menembak
    burung_hantu: null, // contoh: "/static/assets/audio/towers/owl.mp3"
    lampu: null,        // contoh: "/static/assets/audio/towers/lamp.mp3"
    pestisida: "/static/assets/audio/towers/pestisida.mp3",    // contoh: "/static/assets/audio/towers/spray.mp3"
  },
  ui: {
    click: null,        // klik tombol
    build: null,        // menara selesai dibangun
    pest: null,         // kartu hama baru muncul
    leak: null,         // hama lolos ke sawah
    win: null,          // level selesai
    lose: null,         // sawah habis
  },
};

// Kalau file di atas tidak ada atau gagal dimuat, audio.js otomatis
// memakai suara sintesis Web Audio supaya game tetap berbunyi.
