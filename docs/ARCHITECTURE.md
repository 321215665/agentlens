# 架构（三省六部）

## 模块边界

```
agentlens/
├── engine.py    # 三省六部流水线核心（太子/中书省/门下省/尚书省/六部/御史台）
├── events.py    # 观测事件模型
├── store.py     # SQLite 事件存储
├── demo.py      # 示例流水线
├── server.py    # 观测台 Web 服务（FastAPI）
└── web/         # 单页仪表盘（index.html）
```

## 流水线生命周期

1. **太子**（`triage`）：解析消息、判型定级、赋优先级。
2. **中书省**（`draft`）：生成执行草案（方案/计划）。
3. **门下省**（`review`）：审核草案，返回 `Outcome`；不过 → 驳回终止。
4. **尚书省**（`dispatch`）：根据领域选定六部之一。
5. **六部**（`execute`）：对应部门执行，产出结果。
6. **御史台**（`verify`）：验收 `Outcome`；不过 → 打回对应部门重做（`max_retries` 上限）；过 → 完成输出。

## 扩展点（good-first-issue 候选）

- 新增 六部 部门实现（如 兵部：基础设施巡检）。
- 把 `on_event` 接到真实 Agent 框架（Cline/Continue/aider）。
- 仪表盘加成本/token 统计、耗时分布、重试回放。
- 打包为单二进制（PyInstaller）与 Docker 镜像。
