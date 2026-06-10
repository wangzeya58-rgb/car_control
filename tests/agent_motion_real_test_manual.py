#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Agent 短动作低速实车手动验证入口。

默认 dry-run，不初始化真实 ROS / HTTP backend，不发控制命令。
只有显式传入 --execute 才会创建 RobotSkillAPI 并执行一个动作。
"""

import argparse
import os
import sys


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

AGENT_DIR = os.path.join(
    PROJECT_ROOT,
    "car_control_agent"
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT
    )

if AGENT_DIR not in sys.path:
    sys.path.insert(
        0,
        AGENT_DIR
    )


SUPPORTED_BACKENDS = (
    "ros",
    "http"
)

SUPPORTED_ACTIONS = (
    "stop",
    "turn_left",
    "turn_right",
    "forward",
    "backward",
    "search"
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Agent 短动作低速实车手动验证入口"
    )
    parser.add_argument(
        "--backend",
        choices=SUPPORTED_BACKENDS,
        required=True,
        help="真实后端类型"
    )
    parser.add_argument(
        "--action",
        choices=SUPPORTED_ACTIONS,
        required=True,
        help="本次只执行一个动作"
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=0.2,
        help="短动作持续时间，stop 动作会忽略该参数"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只打印动作计划，不初始化真实后端"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="显式允许真实执行动作"
    )
    return parser.parse_args()


def print_safety_notice(args):
    print("Agent 短动作实车验证入口")
    print("backend: {}".format(args.backend))
    print("action: {}".format(args.action))
    print("duration: {:.3f}s".format(args.duration))
    print()
    print("安全提示：")
    print("- 确认小车架空或周围安全")
    print("- 手靠近 Ctrl+C")
    print("- 不要使用 tee")
    print("- 每次只测一个动作")
    print()


def execute_action(args):
    from robot_skill_api import RobotSkillAPI

    robot = RobotSkillAPI(
        backend=args.backend
    )

    try:
        if args.action == "stop":
            return robot.stop_robot()

        if args.action == "turn_left":
            return robot.turn_left_short(
                duration=args.duration
            )

        if args.action == "turn_right":
            return robot.turn_right_short(
                duration=args.duration
            )

        if args.action == "forward":
            return robot.move_forward_short(
                duration=args.duration
            )

        if args.action == "backward":
            return robot.move_backward_short(
                duration=args.duration
            )

        if args.action == "search":
            return robot.search_target(
                target_class="person"
            )

        raise ValueError("unsupported action: {}".format(args.action))

    except KeyboardInterrupt:
        print("\n收到 Ctrl+C，执行安全停车")
        robot.stop_robot()
        raise


def main():
    args = parse_args()
    print_safety_notice(args)

    if not args.execute:
        print("即将执行动作，但当前为 dry-run，不会控制小车。")
        print("如需真实执行，必须显式增加 --execute。")
        return 0

    result = execute_action(args)
    print("执行结果：")
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
