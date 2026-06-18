from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
import os
import sys


def get_app_root() -> Path:
    """Return project root in source mode, or PyInstaller bundle root in frozen mode."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


ROOT_DIR = get_app_root()
FRONTEND_DIST = Path(os.environ.get("CODRONE_FRONTEND_DIST", str(ROOT_DIR / "frontend" / "dist")))

try:
    from codrone_edu.drone import Drone  # type: ignore
except Exception:  # pragma: no cover - allows dry-run without package/hardware
    Drone = None  # type: ignore

CommandType = Literal[
    "pair",
    "takeoff",
    "land",
    "emergency_stop",
    "hover",
    "move_forward",
    "move_backward",
    "move_left",
    "move_right",
    "turn_left",
    "turn_right",
]


class Command(BaseModel):
    type: CommandType
    args: dict[str, Any] = Field(default_factory=dict)


class RunRequest(BaseModel):
    commands: list[Command]
    dry_run: bool = True


class RunResponse(BaseModel):
    ok: bool
    dry_run: bool
    logs: list[str]
    generated_python: str


app = FastAPI(title="CoDrone EDU Japanese Blockly Runner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def clamp_float(value: Any, min_value: float, max_value: float, default: float) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    return max(min_value, min(max_value, v))


def clamp_int(value: Any, min_value: int, max_value: int, default: int) -> int:
    try:
        v = int(value)
    except (TypeError, ValueError):
        return default
    return max(min_value, min(max_value, v))


def command_to_python(command: Command) -> str:
    t = command.type
    a = command.args
    if t == "pair":
        port = str(a.get("port", "")).strip()
        return f'drone.pair(port_name="{port}")' if port else "drone.pair()"
    if t == "takeoff":
        return "drone.takeoff()"
    if t == "land":
        return "drone.land()"
    if t == "emergency_stop":
        return "drone.emergency_stop()"
    if t == "hover":
        seconds = clamp_int(a.get("seconds"), 1, 30, 3)
        return f"drone.hover({seconds})"
    if t in {"move_forward", "move_backward", "move_left", "move_right"}:
        distance = clamp_float(a.get("distance"), 10, 500, 50)
        speed = clamp_float(a.get("speed"), 0.1, 2.0, 1.0)
        return f'drone.{t}(distance={distance:g}, units="cm", speed={speed:g})'
    if t in {"turn_left", "turn_right"}:
        degree = clamp_int(a.get("degree"), 1, 180, 90)
        timeout = clamp_int(a.get("timeout"), 1, 10, 3)
        return f"drone.{t}({degree}, {timeout})"
    raise ValueError(f"Unsupported command: {t}")


def generate_python(commands: list[Command]) -> str:
    lines = [
        "from codrone_edu.drone import *",
        "",
        "drone = Drone()",
    ]
    lines.extend(command_to_python(command) for command in commands)
    if not any(c.type == "close" for c in commands):
        lines.append("drone.close()")
    return "\n".join(lines) + "\n"


def execute_commands(commands: list[Command], dry_run: bool) -> list[str]:
    logs: list[str] = []
    drone = None

    if dry_run:
        for command in commands:
            logs.append(f"DRY RUN: {command_to_python(command)}")
        logs.append("DRY RUN: drone.close()")
        return logs

    if Drone is None:
        raise HTTPException(status_code=500, detail="codrone_edu package is not available")

    try:
        drone = Drone()
        for command in commands:
            t = command.type
            a = command.args
            logs.append(f"RUN: {command_to_python(command)}")

            if t == "pair":
                port = str(a.get("port", "")).strip()
                if port:
                    drone.pair(port_name=port)
                else:
                    drone.pair()
            elif t == "takeoff":
                drone.takeoff()
            elif t == "land":
                drone.land()
            elif t == "emergency_stop":
                drone.emergency_stop()
            elif t == "hover":
                drone.hover(clamp_int(a.get("seconds"), 1, 30, 3))
            elif t in {"move_forward", "move_backward", "move_left", "move_right"}:
                fn = getattr(drone, t)
                fn(
                    distance=clamp_float(a.get("distance"), 10, 500, 50),
                    units="cm",
                    speed=clamp_float(a.get("speed"), 0.1, 2.0, 1.0),
                )
            elif t in {"turn_left", "turn_right"}:
                fn = getattr(drone, t)
                fn(
                    clamp_int(a.get("degree"), 1, 180, 90),
                    clamp_int(a.get("timeout"), 1, 10, 3),
                )
        logs.append("RUN: drone.close()")
        return logs
    finally:
        if drone is not None:
            try:
                drone.close()
            except Exception as exc:  # pragma: no cover
                logs.append(f"WARN: close failed: {exc}")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"ok": True, "codrone_edu_available": Drone is not None}


@app.post("/run", response_model=RunResponse)
def run_program(request: RunRequest) -> RunResponse:
    if len(request.commands) > 50:
        raise HTTPException(status_code=400, detail="Too many commands. Max is 50.")

    generated = generate_python(request.commands)
    logs = execute_commands(request.commands, request.dry_run)
    return RunResponse(ok=True, dry_run=request.dry_run, logs=logs, generated_python=generated)


@app.get("/favicon.ico")
def favicon() -> FileResponse | HTMLResponse:
    icon_path = FRONTEND_DIST / "favicon.ico"
    if icon_path.exists():
        return FileResponse(icon_path)
    return HTMLResponse(status_code=404, content="favicon not found")


@app.get("/manifest.webmanifest")
def manifest() -> FileResponse | HTMLResponse:
    manifest_path = FRONTEND_DIST / "manifest.webmanifest"
    if manifest_path.exists():
        return FileResponse(manifest_path, media_type="application/manifest+json")
    return HTMLResponse(status_code=404, content="manifest not found")


@app.get("/icon-{size}.png")
def icon(size: str) -> FileResponse | HTMLResponse:
    icon_path = FRONTEND_DIST / f"icon-{size}.png"
    if icon_path.exists():
        return FileResponse(icon_path, media_type="image/png")
    return HTMLResponse(status_code=404, content="icon not found")


@app.get("/")
def serve_index() -> FileResponse | HTMLResponse:
    index_path = FRONTEND_DIST / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse(
        status_code=200,
        content="""
        <h1>CoDrone EDU 日本語ブロック教材エディタ</h1>
        <p>frontend/dist がありません。先に setup_windows.bat を実行してください。</p>
        """,
    )


if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")
