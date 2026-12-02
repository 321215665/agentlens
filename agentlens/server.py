"""观测台 Web 服务：FastAPI 提供 API，serve 单页仪表盘。"""

from __future__ import annotations

from pathlib import Path

from .store import Store

WEB_DIR = Path(__file__).parent / "web"


def run_server(port: int = 8777) -> None:
    try:
        from fastapi import FastAPI
        from fastapi.responses import FileResponse, JSONResponse
        import uvicorn
    except ImportError as e:  # pragma: no cover
        raise SystemExit(f"缺少依赖：{e}（请先 pip install fastapi uvicorn）")

    store = Store()

    app = FastAPI(title="agentlens 观测台")

    @app.get("/api/stats")
    def stats():
        return JSONResponse(store.stats())

    @app.get("/api/tasks")
    def tasks():
        return JSONResponse(store.tasks())

    @app.get("/api/tasks/{task_id}")
    def task(task_id: str):
        return JSONResponse(store.task_events(task_id))

    @app.get("/")
    def index():
        return FileResponse(WEB_DIR / "index.html")

    print(f"观测台已启动： http://127.0.0.1:{port}")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
