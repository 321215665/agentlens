"""兵部执行器（基础设施巡检）测试。"""

from __future__ import annotations

import socket

from agentlens.engine import Department, Outcome, Pipeline, Task
from agentlens.ministries import (
    build_infra_pipeline,
    disk_free_gb,
    infra_execute,
    port_reachable,
    run_infra_demo,
    verify_infra,
)


def test_disk_free_gb_positive():
    """磁盘剩余空间应为一个正数。"""
    assert disk_free_gb() > 0


def test_port_reachable_true():
    """监听中的端口应判定可达。"""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(1)
    port = s.getsockname()[1]
    try:
        assert port_reachable("127.0.0.1", port, timeout=0.5) is True
    finally:
        s.close()


def test_port_reachable_false():
    """未监听的端口应判定不可达（用高端口，避免占用）。"""
    assert port_reachable("127.0.0.1", 59999, timeout=0.5) is False


def test_infra_execute_disk_default():
    """默认检查磁盘，应产出 ok=True 与结果结构。"""
    t = infra_execute(Task(payload=None))
    assert t.result["ok"] is True
    assert t.result["checks"][0]["name"].startswith("disk_free")
    assert t.result["detail"]


def test_infra_execute_unknown_check_fails():
    """未知检查项应导致 ok=False。"""
    t = infra_execute(Task(payload={"checks": ["bogus"]}))
    assert t.result["ok"] is False
    assert t.result["checks"][0]["ok"] is False


def test_verify_infra():
    assert verify_infra(Task(result={"ok": True, "detail": "x"})).ok is True
    assert verify_infra(Task(result={"ok": False, "detail": "x"})).ok is False
    assert verify_infra(Task(result=None)).ok is False


def test_build_infra_pipeline_flows_to_done():
    """三省六部流水线跑兵部巡检，应到达「完成」。"""
    seen = []
    p = build_infra_pipeline(on_event=lambda stage, t: seen.append(stage))
    t = p.run(Task(title="巡检", payload={"checks": ["disk"]}))
    assert t.status == "完成"
    assert t.department == Department.BING_BU
    assert "太子分拣" in seen and "六部执行" in seen and "御史台验证" in seen


def test_build_infra_pipeline_fails_then_archived():
    """持续失败的巡检应打回重试，超出上限后归档（不通过）。"""
    p = build_infra_pipeline(max_retries=1)
    t = p.run(Task(title="巡检", payload={"checks": ["bogus"]}))
    assert t.retries >= 1
    assert "超出重试上限" in t.status
    assert any("打回" in x or "重做" in x for x in t.trace)


def test_run_infra_demo_completes():
    """演示任务应完整跑通并返回完成状态。"""
    t = run_infra_demo(store=None)
    assert t.status == "完成"
    assert t.result["ok"] is True
