"""FastAPI server: serves the client and streams Pycairo-rendered JPEG
frames over WebSocket. Rendering is event-driven: a frame is sent only
when game state changes (player action or a simulation tick while a wave
is active).
"""
import asyncio
import io
import json
import time
from pathlib import Path

from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image

from engine.config import load_config
from engine.game import Game
from graphics.renderer import Renderer
from graphics import layout as L

TICK = 0.125  # 8 simulation ticks/second while a wave is active

BASE = Path(__file__).resolve().parent
CLIENT = BASE.parent / "client"

app = FastAPI()
app.mount("/static", StaticFiles(directory=CLIENT), name="static")

CFG = load_config()


@app.get("/")
def index():
    return FileResponse(CLIENT / "index.html")


def encode_jpeg(surface, quality=70):
    w, h = surface.get_width(), surface.get_height()
    buf = bytes(surface.get_data())
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", surface.get_stride())
    img = img.convert("RGB")
    out = io.BytesIO()
    img.save(out, "JPEG", quality=quality)
    return out.getvalue()


async def send_frame(ws, surface):
    await ws.send_bytes(encode_jpeg(surface))


@app.websocket("/ws")
async def ws_session(ws: WebSocket):
    await ws.accept()
    game = Game(CFG)
    renderer = Renderer()
    await send_frame(ws, renderer.draw(game, CFG))

    inbox = asyncio.Queue()

    async def reader():
        try:
            while True:
                msg = await ws.receive_text()
                inbox.put_nowait(msg)
        except Exception:
            pass

    reader_task = asyncio.create_task(reader())
    last = time.monotonic()
    acc = 0.0
    try:
        while True:
            dirty = False
            while not inbox.empty():
                raw = inbox.get_nowait()
                try:
                    data = json.loads(raw)
                except (ValueError, TypeError):
                    continue
                t = data.get("type")
                if t == "click":
                    game.handle_click(data["x"], data["y"])
                elif t == "start":
                    game.start_wave()
                elif t == "pause":
                    game.toggle_pause()
                elif t == "speed":
                    game.cycle_speed()
                elif t == "select":
                    game.selected = int(data.get("index", 0))
                dirty = True

            now = time.monotonic()
            dt = now - last
            last = now

            if game.wave_active and not game.paused and not game.finished:
                acc += dt * game.speed
                steps = 0
                while acc >= TICK and steps < 5:
                    game.update(TICK)
                    acc -= TICK
                    steps += 1
                if steps:
                    dirty = True
            else:
                acc = 0.0

            if dirty:
                await send_frame(ws, renderer.draw(game, CFG))
            await asyncio.sleep(0.01)
    finally:
        reader_task.cancel()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, app_dir=str(BASE))
