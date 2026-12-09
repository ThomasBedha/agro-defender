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
from starlette.websockets import WebSocketDisconnect

from engine.config import load_config
from engine.game import Game
from graphics.renderer import Renderer
from graphics import layout as L

TICK = 1 / 60  # 60 simulation ticks/second while a wave is active
FRAME_INTERVAL = 0.045  # ~21 fps; Windows asyncio timers round up to ~15.6 ms

BASE = Path(__file__).resolve().parent
CLIENT = BASE.parent / "client"

app = FastAPI()
app.mount("/static", StaticFiles(directory=CLIENT), name="static")

CFG = load_config()


@app.get("/")
def index():
    return FileResponse(CLIENT / "index.html")


@app.get("/data/{name}")
def data_file(name: str):
    safe = "".join(ch for ch in name if ch.isalnum() or ch in "-_")
    path = CLIENT / "data" / f"{safe}.json"
    if not path.is_file():
        return FileResponse(CLIENT / "index.html", status_code=404)
    return FileResponse(path, media_type="application/json")


def encode_jpeg(surface, quality=78):
    w, h = surface.get_width(), surface.get_height()
    buf = bytes(surface.get_data())
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", surface.get_stride())
    img = img.convert("RGB")
    out = io.BytesIO()
    img.save(out, "JPEG", quality=quality, optimize=False)
    return out.getvalue()


async def send_frame(ws, surface):
    await ws.send_bytes(encode_jpeg(surface))


def level_payload(game):
    return json.dumps({
        "type": "level",
        "index": game.level_index,
        "name": game.level_name,
        "new_pests": game.cfg.get("new_pests", []),
        "hint": game.cfg.get("hint", ""),
        "level_count": game.level_count,
        "level_index": game.level_index,
        "towers": [
            {"key": key, "name": info["name"], "cost": info["cost"]}
            for key, info in game.cfg["towers"].items()
        ],
    })


@app.websocket("/ws")
async def ws_session(ws: WebSocket, level: int = 0):
    await ws.accept()
    level = max(0, min(level, len(CFG.get("levels", [1])) - 1))
    game = Game(CFG, level)
    game.screen = "menu"
    renderer = Renderer()
    sent_level = None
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
    last_frame = 0.0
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
                    game.selected = max(0, min(int(data.get("index", 0)), 2))
                elif t == "level":
                    game.start_level(max(0, min(int(data.get("index", 0)), 2)))
                elif t == "menu":
                    game.back_to_menu()
                elif t == "restart":
                    game.reset()
                if game.screen == "play" and game.level_index != sent_level:
                    sent_level = game.level_index
                    await ws.send_text(level_payload(game))
                elif game.screen != "play":
                    sent_level = None
                dirty = True

            now = time.monotonic()
            dt = now - last
            last = now

            if game.screen == "play" and game.wave_active and not game.paused and not game.finished:
                acc += dt
                steps = 0
                while acc >= TICK and steps < 5:
                    game.update(TICK)
                    acc -= TICK
                    steps += 1
                if steps:
                    dirty = True
            else:
                acc = 0.0

            if dirty and now - last_frame >= FRAME_INTERVAL:
                last_frame = now
                surface = renderer.draw(game, CFG)
                payload = await asyncio.to_thread(encode_jpeg, surface)
                await ws.send_bytes(payload)
                for event in game.take_events():
                    await ws.send_text(json.dumps(event))
                shots = game.take_shots()
                if shots:
                    await ws.send_text(json.dumps({"type": "shots", "counts": shots}))
            await asyncio.sleep(0.006)
    except WebSocketDisconnect:
        pass
    finally:
        reader_task.cancel()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8001, app_dir=str(BASE))
