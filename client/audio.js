// Small synthesized sounds so the game ships without binary assets.
const Sound = (() => {
  let ctx = null;
  let muted = false;

  function ready() {
    if (!ctx) {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      if (!Ctor) return null;
      ctx = new Ctor();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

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

  return {
    build: () => {
      blip(420, 0.09, "square", 0.05);
      blip(620, 0.12, "square", 0.04);
    },
    leak: () => slide(300, 120, 0.28, "sawtooth", 0.05),
    newPest: () => {
      blip(700, 0.1, "triangle", 0.05);
      blip(950, 0.14, "triangle", 0.04);
    },
    wave: () => slide(260, 520, 0.18, "sine", 0.05),
    win: () => {
      [523, 659, 784].forEach((f, i) => setTimeout(() => blip(f, 0.18, "sine", 0.06), i * 110));
    },
    lose: () => slide(320, 90, 0.5, "sawtooth", 0.06),
    toggle(on) {
      muted = !on;
    },
    get muted() {
      return muted;
    },
  };
})();
