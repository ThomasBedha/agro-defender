// Client: display server-rendered frames on a canvas, send player input.
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const statusEl = document.getElementById("status");

const img = new Image();
let lastUrl = null;

let ws = null;
let reconnectTimer = null;

function connect() {
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  ws = new WebSocket(`${proto}//${location.host}/ws`);
  ws.binaryType = "arraybuffer";

  ws.onopen = () => {
    statusEl.textContent = "Terhubung";
    statusEl.style.color = "#8fc35a";
  };

  ws.onmessage = (ev) => {
    const blob = new Blob([ev.data], { type: "image/jpeg" });
    const url = URL.createObjectURL(blob);
    img.onload = () => {
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
      if (lastUrl) URL.revokeObjectURL(lastUrl);
      lastUrl = url;
    };
    img.src = url;
  };

  ws.onclose = () => {
    statusEl.textContent = "Terputus, menyambung ulang...";
    statusEl.style.color = "#e88";
    clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(connect, 1500);
  };

  ws.onerror = () => ws.close();
}

function send(obj) {
  if (ws && ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(obj));
}

// Map mouse position to canvas internal coordinates (canvas may be scaled by CSS)
function canvasXY(ev) {
  const rect = canvas.getBoundingClientRect();
  return {
    x: (ev.clientX - rect.left) * (canvas.width / rect.width),
    y: (ev.clientY - rect.top) * (canvas.height / rect.height),
  };
}

canvas.addEventListener("click", (ev) => {
  const { x, y } = canvasXY(ev);
  send({ type: "click", x, y });
});

canvas.addEventListener("contextmenu", (ev) => ev.preventDefault());

window.addEventListener("keydown", (ev) => {
  if (ev.key >= "1" && ev.key <= "3") {
    send({ type: "select", index: parseInt(ev.key, 10) - 1 });
  } else if (ev.code === "Space") {
    ev.preventDefault();
    send({ type: "start" });
  } else if (ev.key.toLowerCase() === "p") {
    send({ type: "pause" });
  } else if (ev.key.toLowerCase() === "f") {
    send({ type: "speed" });
  }
});

connect();
