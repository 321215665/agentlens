"""观测事件模型：记录任务流经三省六部各阶段的事件（供仪表盘/回放）。"""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Event:
    """一次流水线阶段事件。"""

    task_id: str
    stage: str
    dept: str
    ts: float = field(default_factory=time.time)
    status: str = ""
    message: str = ""
    meta: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
