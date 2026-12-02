"""CLI：agentlens serve 启动观测台，agentlens demo 跑一个演示任务。"""

from __future__ import annotations

import argparse

from . import __version__
from .demo import run_demo
from .ministries import run_infra_demo
from .server import run_server


def main() -> None:
    parser = argparse.ArgumentParser(prog="agentlens", description="AI Agent 观测台 · 三省六部流水线")
    parser.add_argument("--version", action="version", version=f"agentlens {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("serve", help="启动观测台 Web 服务").add_argument("--port", type=int, default=8777)
    sub.add_parser("demo", help="跑一个演示任务并记录事件")
    sub.add_parser("demo-infra", help="跑兵部基础设施巡检演示并记录事件")
    args = parser.parse_args()

    if args.cmd == "serve":
        run_server(port=args.port)
    elif args.cmd == "demo":
        run_demo()
    elif args.cmd == "demo-infra":
        task = run_infra_demo(store=None)
        print(f"任务 {task.id} 完成：{task.status}")
        for line in task.trace:
            print(" ", line)


if __name__ == "__main__":
    main()
