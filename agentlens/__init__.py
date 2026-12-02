"""agentlens —— AI Agent 观测台 · 三省六部流水线引擎。

太子(分拣) → 中书省(起草) → 门下省(审核) → 尚书省(派发) → 六部(执行) → 御史台(验证)
"""

from .engine import Department, Outcome, Pipeline, Stage, Task

__all__ = ["Department", "Outcome", "Pipeline", "Stage", "Task"]
__version__ = "0.1.0"
