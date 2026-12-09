// Client: show server-rendered frames, send input, drive the learning panels.
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const statusEl = document.getElementById("status");
const modal = document.getElementById("modal");
const towerList = document.getElementById("tower-keys");

let ws = null;
let reconnectTimer = null;
let lastUrl = null;
let pests = {};
let levelInfo = null;
let pestQueue = [];
let showingPest = null;
const seenPests = new Set();

const img = new Image();

/* ---------- connection ---------- */
function connect() {
  if (ws) {
    ws.onclose = null;
    ws.close();
  }
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(`${proto}//${location.host}/ws`);
  ws.binaryType = "arraybuffer";

  ws.onopen = () => {
    statusEl.textContent = "Terhubung";
    statusEl.classList.remove("is-down");
  };

  ws.onmessage = (ev) => {
    if (typeof ev.data === "string") {
      handleEvent(JSON.parse(ev.data));
      return;
    }
    const url = URL.createObjectURL(new Blob([ev.data], { type: "image/jpeg" }));
    img.onload = () => {
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      if (lastUrl) URL.revokeObjectURL(lastUrl);
      lastUrl = url;
    };
    img.src = url;
  };

  ws.onclose = () => {
    statusEl.textContent = "Terputus, menyambung ulang...";
    statusEl.classList.add("is-down");
    clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(connect, 1500);
  };

  ws.onerror = () => ws.close();
}

function send(obj) {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(obj));
}

function handleEvent(ev) {
  if (ev.type === "level") {
    onLevel(ev);
  } else if (ev.type === "level_start") {
    Sound.unlock();
  } else if (ev.type === "shots") {
    Object.entries(ev.counts || {}).forEach(([kind, n]) => {
      if (n > 0) Sound.tower(kind);
    });
  } else if (ev.type === "build") {
    Sound.build();
  } else if (ev.type === "pest" && pests[ev.kind] && !seenPests.has(ev.kind)) {
    pestQueue.push(ev.kind);
    Sound.pest();
    maybeShowNextPest();
  } else if (ev.type === "leak") {
    Sound.leak();
  } else if (ev.type === "level_done") {
    ev.won ? Sound.win() : Sound.lose();
  }
}

function onLevel(ev) {
  levelInfo = ev;
  seenPests.clear();
  pestQueue = [];
  const catatan = document.getElementById("stage-note");
  if (catatan) catatan.textContent = `Level ${ev.index + 1}: ${ev.name}`;
  renderTowerKeys(ev.towers || []);
  const tip = document.getElementById("level-tip");
  if (tip) {
    tip.textContent = ev.hint ? `Tips level ini: ${ev.hint}` : "";
    tip.hidden = !ev.hint;
  }
  (ev.new_pests || []).forEach((kind) => {
    if (pests[kind]) pestQueue.push(kind);
  });
  maybeShowNextPest();
}

function renderTowerKeys(towers) {
  if (!towerList) return;
  towerList.innerHTML = "";
  towers.forEach((tower, index) => {
    const item = document.createElement("li");
    item.innerHTML = `<kbd>${index + 1}</kbd> ${tower.name} <span>${tower.cost} Poin</span>`;
    towerList.appendChild(item);
  });
}

/* ---------- pest cards ---------- */
function maybeShowNextPest() {
  if (showingPest || !modal.hidden) return;
  const kind = pestQueue.shift();
  if (!kind) return;
  seenPests.add(kind);
  Sound.pest();
  openPest(kind);
}

function openPest(kind) {
  const pest = pests[kind];
  if (!pest) return;
  showingPest = kind;
  document.getElementById("modal-tag").textContent = pest.kind;
  document.getElementById("modal-title").textContent = pest.name;
  document.getElementById("modal-source").textContent = pest.source;
  document.getElementById("modal-cause").textContent = pest.cause;
  document.getElementById("modal-treatment").textContent = pest.treatment;
  document.getElementById("modal-note").textContent = pest.note;
  modal.hidden = false;
  document.getElementById("modal-close").focus();
}

function closePest() {
  modal.hidden = true;
  showingPest = null;
  setTimeout(maybeShowNextPest, 60);
}

document.getElementById("modal-close").addEventListener("click", closePest);
modal.addEventListener("click", (ev) => {
  if (ev.target === modal) closePest();
});

window.addEventListener("keydown", (ev) => {
  Sound.unlock();
  if (ev.key === "Escape" && !modal.hidden) {
    closePest();
    return;
  }
  if (!modal.hidden) return;
  if (ev.key >= "1" && ev.key <= "3") {
    send({ type: "select", index: parseInt(ev.key, 10) - 1 });
  } else if (ev.code === "Space") {
    ev.preventDefault();
    send({ type: "start" });
  } else if (ev.key.toLowerCase() === "p") {
    send({ type: "pause" });
  } else if (ev.key.toLowerCase() === "f") {
    send({ type: "speed" });
  } else if (ev.key.toLowerCase() === "r") {
    send({ type: "restart" });
  } else if (ev.key.toLowerCase() === "m") {
    send({ type: "menu" });
  }
});

/* ---------- tabs ---------- */
document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("is-active", t === tab));
    document.querySelectorAll(".panel").forEach((panel) => {
      panel.classList.toggle("is-active", panel.id === `tab-${tab.dataset.tab}`);
    });
  });
});

/* ---------- side lists ---------- */
function renderPests() {
  const list = document.getElementById("pest-list");
  list.innerHTML = "";
  Object.entries(pests).forEach(([kind, pest]) => {
    const card = document.createElement("article");
    card.className = "card";
    card.innerHTML = `
      <span class="kind">${pest.kind}</span>
      <h4>${pest.name}</h4>
      <p><b>Kenapa muncul.</b> ${pest.cause}</p>
      <p><b>Cara mengatasi.</b> ${pest.treatment}</p>`;
    card.addEventListener("click", () => openPest(kind));
    list.appendChild(card);
  });
}

async function renderSources() {
  const list = document.getElementById("source-list");
  const data = await fetch("/data/sources").then((r) => r.json()).catch(() => []);
  list.innerHTML = "";
  data.forEach((item) => {
    const box = document.createElement("div");
    box.className = "source";
    box.innerHTML = `
      <a href="${item.url}" target="_blank" rel="noopener">${item.title}</a>
      <div class="meta">${item.type.toUpperCase()} · ${item.author} · ${item.year} · ${item.publisher}</div>
      <div class="use">${item.used_for}</div>`;
    list.appendChild(box);
  });
}

/* ---------- canvas input ---------- */
function canvasXY(ev) {
  const rect = canvas.getBoundingClientRect();
  return {
    x: (ev.clientX - rect.left) * (canvas.width / rect.width),
    y: (ev.clientY - rect.top) * (canvas.height / rect.height),
  };
}

canvas.addEventListener("click", (ev) => {
  Sound.click();
  Sound.unlock();
  const { x, y } = canvasXY(ev);
  send({ type: "click", x, y });
});

canvas.addEventListener("contextmenu", (ev) => ev.preventDefault());

const soundToggle = document.getElementById("sound-toggle");
if (soundToggle) {
  soundToggle.addEventListener("click", () => {
    Sound.mute(Sound.muted);
    soundToggle.textContent = Sound.muted ? "Suara: mati" : "Suara: nyala";
  });
}

/* ---------- boot ---------- */
async function boot() {
  pests = await fetch("/data/pests").then((r) => r.json()).catch(() => ({}));
  renderPests();
  renderSources();
  connect();
}

boot();
