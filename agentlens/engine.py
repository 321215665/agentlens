"""三省六部 —— AI 任务流水线核心引擎。

太子(分拣) → 中书省(起草) → 门下省(审核) → 尚书省(派发) → 六部(执行) → 御史台(验证)
失败 → 打回对应部门重做 → 御史台再验 → 成功 → 输出结果
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Protocol


class Department(str, Enum):
    """六部：执行部门。"""

    HU_BU = "户部"        # 数据 / 账务
    LI_BU = "吏部"        # 组织 / 账号
    LI_BU2 = "礼部"       # 内容 / 格式
    BING_BU = "兵部"      # 基础设施 / 系统
    GONG_BU = "工部"      # 工程 / 构建
    XING_BU = "刑部"      # 安全 / 合规


class Stage(str, Enum):
    """流水线阶段。"""

    TRIAGE = "太子分拣"
    DRAFT = "中书省起草"
    REVIEW = "门下省审核"
    DISPATCH = "尚书省派发"
    EXECUTE = "六部执行"
    VERIFY = "御史台验证"
    DONE = "完成"


@dataclass
class Task:
    """一份待办任务（奏章）。"""

    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    title: str = ""
    payload: Any = None
    department: Department | None = None
    priority: int = 3
    result: Any = None
    retries: int = 0
    status: str = "pending"
    trace: list[str] = field(default_factory=list)

    def log(self, msg: str) -> None:
        self.trace.append(f"[{time.strftime('%H:%M:%S')}] {msg}")


class VerifyResult(Protocol):
    @property
    def ok(self) -> bool: ...


@dataclass
class Outcome:
    """验收结果。"""

    ok: bool
    message: str = ""
    detail: Any = None


class Triage(Protocol):
    def __call__(self, task: Task) -> Task: ...


class Draft(Protocol):
    def __call__(self, task: Task) -> Task: ...


class Review(Protocol):
    def __call__(self, task: Task) -> Outcome: ...


class Dispatch(Protocol):
    def __call__(self, task: Task) -> Department: ...


class Execute(Protocol):
    def __call__(self, task: Task) -> Task: ...


class Verify(Protocol):
    def __call__(self, task: Task) -> Outcome: ...


class Pipeline:
    """三省六部流水线：驱动任务流经各署，失败打回对应部门重做。"""

    def __init__(
        self,
        triage: Triage,
        draft: Draft,
        review: Review,
        dispatch: Dispatch,
        executers: dict[Department, Execute],
        verify: Verify,
        max_retries: int = 3,
        on_event: Callable[[str, Task], None] | None = None,
    ) -> None:
        self._triage = triage
        self._draft = draft
        self._review = review
        self._dispatch = dispatch
        self._executers = executers
        self._verify = verify
        self._max_retries = max_retries
        self._on_event = on_event or (lambda _stage, _t: None)

    def _emit(self, stage: str, task: Task) -> None:
        self._on_event(stage, task)

    def run(self, task: Task) -> Task:
        # 太子：消息分拣
        task.status = Stage.TRIAGE.value
        task.log("太子分拣：判型定级")
        self._emit(Stage.TRIAGE.value, task)
        task = self._triage(task)

        # 中书省：起草方案
        task.status = Stage.DRAFT.value
        task.log("中书省起草：生成执行草案")
        self._emit(Stage.DRAFT.value, task)
        task = self._draft(task)

        # 门下省：审核草案
        task.status = Stage.REVIEW.value
        task.log("门下省审核：校验草案")
        self._emit(Stage.REVIEW.value, task)
        outcome = self._review(task)
        if not outcome.ok:
            task.status = f"被门下省驳回：{outcome.message}"
            task.log(f"门下省驳回：{outcome.message}")
            return task

        # 尚书省：派发到六部
        task.status = Stage.DISPATCH.value
        task.department = self._dispatch(task)
        task.log(f"尚书省派发：{task.department.value}")
        self._emit(Stage.DISPATCH.value, task)

        # 六部：执行（失败打回对应部门重做）
        executer = self._executers[task.department]
        while True:
            task.status = f"{task.department.value}执行"
            task.log(f"{task.department.value}执行（第{task.retries + 1}次）")
            self._emit(Stage.EXECUTE.value, task)
            task = executer(task)

            # 御史台：验证
            task.status = Stage.VERIFY.value
            task.log("御史台验证")
            self._emit(Stage.VERIFY.value, task)
            outcome = self._verify(task)
            if outcome.ok:
                task.status = Stage.DONE.value
                task.log(f"御史台验收通过：{outcome.message}")
                self._emit(Stage.DONE.value, task)
                return task

            # 验收失败
            task.retries += 1
            if task.retries > self._max_retries:
                task.status = "驳回刑部：超出重试上限"
                task.log(f"刑部归档：重试{task.retries}次仍失败")
                self._emit("刑部归档", task)
                return task
            task.log(f"御史台驳回，打回{task.department.value}重做：{outcome.message}")
            # 打回对应部门重做（回到六部执行循环顶部）
