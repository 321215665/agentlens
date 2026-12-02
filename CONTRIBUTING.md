# 贡献指南 · CONTRIBUTING

感谢你愿意一起共建 **agentlens**！我们按三省六部精神办事：**简单、可验、不糊弄。**

## 快速开始

```bash
git clone https://github.com/<你的名字>/agentlens.git
cd agentlens
pip install -e ".[server,dev]"
pytest                       # 跑测试
agentlens demo               # 跑演示
agentlens serve              # 本地观测台
```

## 提交 PR 前

1. 先认领 issue 或自己开 issue 说明意图（避免撞车）。
2. 改尽量少的代码；非简单改动先在 issue 里说清方案。
3. 自测：`pytest` 全绿 + `agentlens demo` 能跑通。
4. 提交信息用简洁祈使句（如 `feat: 兵部支持基础设施巡检`）。

## 代码规范

- Python 3.10+，类型注解齐全。
- 新增模块要有对应测试。
- 改动涉及行为时，在 `docs/ARCHITECTURE.md` 同步。

## 行为约定

- 尊重他人、就事论事；不搞人身攻击。
- 维护者 48 小时内响应 PR（除非出差）。
