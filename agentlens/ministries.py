"""兵部执行器：基础设施巡检（磁盘 / 端口可达性）—— 首个社区共建示例。

作为 agentlens 的「六部之一 · 兵部」示例执行器，演示如何：
1. 实现一个 Execute 函数（签名 task -> task），挂到 Pipeline 的 executers[Department.BING_BU]；
2. 产出结构化 result 供御史台验证；
3. 用 build_infra_pipeline() 直接跑通整条三省六部流水线（可配 store 记录事件）。
"""

from __future__ import annotations

import shutil
import socket
from typing import Any, Callable

from .engine import Department, Outcome, Pipeline, Task


# --- 基础巡检工具（可单测） ---

def disk_free_gb(path: str = ".") -> float:
    """返回给定路径所在磁盘的剩余可用空间（GiB）。"""
    usage = shutil.disk_usage(path)
    return round(usage.free / (1024**3), 2)


def port_reachable(host: str, port: int, timeout: float = 1.0) -> bool:
    """TCP 端口可达性探测。"""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


# --- 兵部执行器 ---

def infra_execute(task: Task) -> Task:
    """兵部：基础设施巡检。从 task.payload 读取检查项，产出结构化 result。

    payload 形如：
        {"checks": ["disk", "port:127.0.0.1:8777"], "disk_threshold_gb": 1.0}
    检查项字符串：
        "disk"                    -> 磁盘剩余空间是否高于 disk_threshold_gb（默认 1 GiB）
        "port:<host>:<port>"      -> 指定 TCP 端口是否可达
    result 形如：
        {"ok": bool, "checks": [{"name":..., "ok":..., "info":...}], "detail": "..."}
    """
    payload = task.payload or {}
    checks = payload.get("checks") or ["disk"]
    threshold_gb = float(payload.get("disk_threshold_gb", 1.0))

    results: list[dict[str, Any]] = []
    for c in checks:
        if c == "disk":
            free = disk_free_gb()
            ok = free >= threshold_gb
            results.append(
                {"name": f"disk_free>={threshold_gb}GiB", "ok": ok, "info": f"{free} GiB free"}
            )
        elif c.startswith("port:"):
            _, host, port_str = c.split(":", 2)
            port = int(port_str)
            ok = port_reachable(host, port)
            results.append(
                {"name": f"port {host}:{port}", "ok": ok, "info": "reachable" if ok else "unreachable"}
            )
        else:
            results.append({"name": c, "ok": False, "info": "unknown check"})

    all_ok = all(r["ok"] for r in results)
    task.result = {
        "ok": all_ok,
        "checks": results,
        "detail": "、".join(f"{r['name']}={r['info']}" for r in results),
    }
    return task


def verify_infra(task: Task) -> Outcome:
    """御史台：验收兵部巡检结果。"""
    result = task.result or {}
    ok = bool(result.get("ok"))
    detail = result.get("detail") or "巡检完成"
    return Outcome(ok=ok, message=detail if ok else f"巡检存在未通过项：{detail}")


# --- 完整流水线（可跑通三省六部，供 demo / 测试复用） ---

def build_infra_pipeline(
    max_retries: int = 3,
    on_event: Callable[[str, Task], None] | None = None,
) -> Pipeline:
    def triage(t: Task) -> Task:
        t.title = t.title or "兵部基础设施巡检"
        t.priority = 2
        return t

    def draft(t: Task) -> Task:
        t.payload = t.payload or {"checks": ["disk"]}
        return t

    def review(t: Task) -> Outcome:
        return Outcome(ok=True, message="草案合规，准予推行")

    def dispatch(t: Task) -> Department:
        return Department.BING_BU

    return Pipeline(
        triage=triage,
        draft=draft,
        review=review,
        dispatch=dispatch,
        executers={Department.BING_BU: infra_execute},
        verify=verify_infra,
        max_retries=max_retries,
        on_event=on_event,
    )


def run_infra_demo(store: Any | None = None) -> Task:
    """跑一次兵部巡检演示，可选把事件写入 store（供观测台展示）。"""
    on_event = None
    if store is not None:
        from .events import Event

        def on_event(stage: str, task: Task) -> None:
            store.add(
                Event(
                    task_id=task.id,
                    stage=stage,
                    dept=task.department.value if task.department else "三省",
                    status=task.status,
                    message=task.trace[-1] if task.trace else "",
                    meta={"result": task.result} if stage == "完成" and task.result else {},
                )
            )

    task = build_infra_pipeline(on_event=on_event).run(
        Task(title="兵部基础设施巡检", payload={"checks": ["disk"]})
    )
    return task
