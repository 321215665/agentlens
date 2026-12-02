"""SQLite 事件存储：持久化三省六部事件，供观测台查询。"""

from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any

from .events import Event


class Store:
    def __init__(self, path: str | Path = "agentlens.db") -> None:
        self.path = str(path)
        # FastAPI 同步路由跑在线程池，需允许跨线程访问并加锁
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL,
                stage TEXT NOT NULL,
                dept TEXT NOT NULL,
                ts REAL NOT NULL,
                status TEXT,
                message TEXT,
                meta TEXT
            )
            """
        )
        self._conn.commit()

    def add(self, event: Event) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO events(task_id, stage, dept, ts, status, message, meta) VALUES(?,?,?,?,?,?,?)",
                (
                    event.task_id,
                    event.stage,
                    event.dept,
                    event.ts,
                    event.status,
                    event.message,
                    json.dumps(event.meta, ensure_ascii=False),
                ),
            )
            self._conn.commit()

    def tasks(self) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT e.task_id, COUNT(*) n, MIN(e.ts) started, MAX(e.ts) ended, "
                "(SELECT status FROM events WHERE task_id=e.task_id ORDER BY id DESC LIMIT 1) "
                "FROM events e GROUP BY e.task_id ORDER BY started DESC"
            ).fetchall()
        return [
            {"task_id": r[0], "events": r[1], "started": r[2], "ended": r[3], "status": r[4]}
            for r in rows
        ]

    def task_events(self, task_id: str) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT stage, dept, ts, status, message, meta FROM events WHERE task_id=? ORDER BY ts",
                (task_id,),
            ).fetchall()
        return [
            {
                "stage": r[0],
                "dept": r[1],
                "ts": r[2],
                "status": r[3],
                "message": r[4],
                "meta": json.loads(r[5]) if r[5] else {},
            }
            for r in rows
        ]

    def stats(self) -> dict[str, Any]:
        with self._lock:
            n = self._conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
            t = self._conn.execute("SELECT COUNT(DISTINCT task_id) FROM events").fetchone()[0]
        return {"events": n, "tasks": t}

    def close(self) -> None:
        self._conn.close()
