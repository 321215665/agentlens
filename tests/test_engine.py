from agentlens.engine import Department, Outcome, Pipeline, Task
from agentlens.events import Event


def test_pipeline_flows_through_san_sheng():
    seen = []
    events = []

    def on_event(stage, task):
        seen.append(stage)
        events.append(Event(task_id=task.id, stage=stage, dept="六部", status=task.status))

    def triage(t):
        t.priority = 2
        return t

    def draft(t):
        t.payload = {"plan": "x"}
        return t

    def review(t):
        return Outcome(ok=True, message="准")

    def dispatch(t):
        return Department.HU_BU

    def execute(t):
        t.result = {"balanced": True}
        return t

    def verify(t):
        return Outcome(ok=bool(t.result.get("balanced")), message="验")

    p = Pipeline(triage, draft, review, dispatch, {Department.HU_BU: execute}, verify, on_event=on_event)
    t = p.run(Task(title="t"))

    assert t.status == "完成"
    assert "太子分拣" in seen
    assert "中书省起草" in seen
    assert "门下省审核" in seen
    assert "尚书省派发" in seen
    assert "六部执行" in seen
    assert "御史台验证" in seen


def test_failure_returns_to_department():
    attempts = {"n": 0}

    def execute(t):
        attempts["n"] += 1
        t.result = {"balanced": attempts["n"] >= 2}  # 第一次失败，第二次成功
        return t

    def verify(t):
        return Outcome(ok=bool(t.result.get("balanced")), message="验")

    def review(t):
        return Outcome(ok=True)

    p = Pipeline(
        lambda t: t, lambda t: t, review, lambda t: Department.HU_BU,
        {Department.HU_BU: execute}, verify,
    )
    t = p.run(Task())
    assert attempts["n"] == 2
    assert t.status == "完成"
    assert any("打回" in x or "重做" in x for x in t.trace)
