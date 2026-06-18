from __future__ import annotations

import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

import uvicorn


APP_NAME = "CoDrone EDU 日本語ブロック教材エディタ"
DEFAULT_PORT = 8000


def bundle_root() -> Path:
    """Return the directory that contains bundled resources."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


def find_free_port(preferred: int = DEFAULT_PORT) -> int:
    for port in [preferred, 8001, 8002, 8010, 8080]:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def main() -> None:
    root = bundle_root()
    frontend_dist = root / "frontend" / "dist"
    os.environ["CODRONE_FRONTEND_DIST"] = str(frontend_dist)
    os.environ["CODRONE_LOCAL_APP"] = "1"

    from main import app  # Imported after env is set.

    port = find_free_port(DEFAULT_PORT)
    url = f"http://127.0.0.1:{port}"

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_level="info",
        access_log=False,
    )
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    print("========================================")
    print(APP_NAME)
    print("========================================")
    print(f"ローカルサーバー: {url}")
    print("この画面を閉じるとアプリも停止します。")
    print("実機を動かす前は、必ずシミュレーション実行をONにして確認してください。")
    print("========================================")

    # Give uvicorn a moment to start, then open the default browser.
    time.sleep(1.3)
    webbrowser.open(url)

    try:
        while thread.is_alive():
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n終了しています...")
        server.should_exit = True
        thread.join(timeout=5)


if __name__ == "__main__":
    main()
