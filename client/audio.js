// Audio: pakai file dari INTERFACE (audio-config.js) bila ada, kalau tidak
// pakai sintesis Web Audio. Semua suara lewat satu AudioContext.
const Sound = (() => {
  const cfg = window.AUDIO || {};
  const paths = cfg.towers || {};
  const ui = cfg.ui || {};
  const files = {};
  let ctx = null;
  let music = null;
  let muted = localStorage.getItem("agro.muted") === "1";
  let lastShot = {};

  function ready() {
    if (!ctx) {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      if (!Ctor) return null;
      ctx = new Ctor();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  /* ---------- sintesis cadangan ---------- */
  function blip(freq, dur, type = "sine", gain = 0.08) {
    const ac = ready();
    if (!ac || muted) return;
    const osc = ac.createOscillator();
    const amp = ac.createGain();
    osc.type = type;
    osc.frequency.value = freq;
    amp.gain.setValueAtTime(gain, ac.currentTime);
    amp.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + dur);
    osc.connect(amp).connect(ac.destination);
    osc.start();
    osc.stop(ac.currentTime + dur);
  }

  function slide(from, to, dur, type = "triangle", gain = 0.07) {
    const ac = ready();
    if (!ac || muted) return;
    const osc = ac.createOscillator();
    const amp = ac.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(from, ac.currentTime);
    osc.frequency.exponentialRampToValueAtTime(to, ac.currentTime + dur);
    amp.gain.setValueAtTime(gain, ac.currentTime);
    amp.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + dur);
    osc.connect(amp).connect(ac.destination);
    osc.start();
    osc.stop(ac.currentTime + dur);
  }

  /* ---------- pemutar file (kalau ada) ---------- */
  function loadFile(name, src) {
    if (!src) return null;
    const audio = new Audio(src);
    audio.preload = "auto";
    files[name] = audio;
    return audio;
  }

  function playFile(name) {
    const audio = files[name];
    if (!audio) return false;
    const dup = audio.cloneNode();
    dup.volume = 0.55;
    dup.play().catch(() => {});
    return true;
  }

  function play(kind, fallback) {
    if (muted) return;
    if (playFile(kind)) return;
    fallback();
  }

  /* ---------- musik latar ---------- */
  function startMusic() {
    if (muted || !music) return;
    music.volume = (cfg.music && cfg.music.volume) || 0.3;
    music.loop = !cfg.music || cfg.music.loop !== false;
    music.play().catch(() => {});
  }

  function stopMusic() {
    if (music) music.pause();
  }

  /* ---------- isi awal ---------- */
  if (cfg.music && cfg.music.src) {
    music = new Audio(cfg.music.src);
    music.loop = true;
  }
  loadFile("ui_click", ui.click);
  loadFile("ui_build", ui.build);
  loadFile("ui_pest", ui.pest);
  loadFile("ui_leak", ui.leak);
  loadFile("ui_win", ui.win);
  loadFile("ui_lose", ui.lose);
  loadFile("tower_burung_hantu", paths.burung_hantu);
  loadFile("tower_lampu", paths.lampu);
  loadFile("tower_pestisida", paths.pestisida);

  return {
    unlock() {
      ready();
      startMusic();
    },
    click: () => play("ui_click", () => blip(520, 0.06, "square", 0.04)),
    build: () => play("ui_build", () => {
      blip(420, 0.09, "square", 0.05);
      blip(620, 0.12, "square", 0.04);
    }),
    pest: () => play("ui_pest", () => {
      blip(700, 0.1, "triangle", 0.05);
      blip(950, 0.14, "triangle", 0.04);
    }),
    leak: () => play("ui_leak", () => slide(300, 120, 0.28, "sawtooth", 0.05)),
    win: () => play("ui_win", () => {
      [523, 659, 784].forEach((f, i) =>
        setTimeout(() => blip(f, 0.18, "sine", 0.06), i * 110));
    }),
    lose: () => play("ui_lose", () => slide(320, 90, 0.5, "sawtooth", 0.06)),
    tower(kind) {
      const now = performance.now();
      if (lastShot[kind] && now - lastShot[kind] < 90) return;
      lastShot[kind] = now;
      if (playFile(`tower_${kind}`)) return;
      if (kind === "burung_hantu") slide(220, 150, 0.16, "sine", 0.05);
      else if (kind === "lampu") blip(880, 0.05, "square", 0.03);
      else slide(520, 300, 0.12, "sawtooth", 0.035);
    },
    mute(on) {
      muted = !on;
      localStorage.setItem("agro.muted", muted ? "1" : "0");
      if (muted) stopMusic();
      else startMusic();
    },
    get muted() {
      return muted;
    },
  };
})();
