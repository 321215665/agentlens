"""演示：用三省六部跑一个示例任务，把事件写入 store，供观测台展示。"""

from __future__ import annotations

from .engine import Department, Outcome, Pipeline, Task
from .events import Event
from .store import Store


def build_pipeline(store: Store) -> Pipeline:
    def on_event(stage: str, task: Task) -> None:
        store.add(
            Event(
                task_id=task.id,
                stage=stage,
                dept=(task.department.value if task.department else "三省"),
                status=task.status,
                message=task.trace[-1] if task.trace else "",
            )
        )

    def triage(t: Task) -> Task:
        t.title = t.title or "示例奏章：处理年度账目"
        t.priority = 2
        return t

    def draft(t: Task) -> Task:
        t.payload = {"plan": "汇总账目、核对往来、出具报表"}
        return t

    def review(t: Task) -> Outcome:
        return Outcome(ok=True, message="草案合规，准予推行")

    def dispatch(t: Task) -> Department:
        return Department.HU_BU  # 户部：数据/账务

    def execute_hu(t: Task) -> Task:
        t.result = {"rows": 128, "balanced": True}
        return t

    def verify(t: Task) -> Outcome:
        ok = getattr(t.result, "get", lambda k, d=None: d)(("balanced"), False) if isinstance(t.result, dict) else False
        return Outcome(ok=bool(ok), message="账目平准" if ok else "账目不符")

    return Pipeline(
        triage=triage,
        draft=draft,
        review=review,
        dispatch=dispatch,
        executers={Department.HU_BU: execute_hu},
        verify=verify,
        on_event=on_event,
    )


def run_demo() -> None:
    store = Store()
    task = build_pipeline(store).run(Task(title="年度账目清查"))
    print(f"任务 {task.id} 完成：{task.status}")
    for line in task.trace:
        print(" ", line)
