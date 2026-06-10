#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from robot_skill_api import RobotSkillAPI
from llm_command_parser import parse_llm_command
from voice_input import listen_once


def execute_command(command, robot):
    """
    使用本地规则解析命令，并通过 HTTP 后端执行。
    """

    robot_status = robot.get_robot_status()

    parsed = parse_llm_command(
        command,
        robot_status,
        use_llm=False
    )

    skill = parsed.get("skill")
    target_class = parsed.get("target_class")

    if skill == "set_led_color":
        return robot.set_led_color(
            parsed.get("color")
        )

    if skill == "follow_target":
        return robot.follow_target(
            target_class
        )

    if skill == "search_target":
        return robot.search_target(
            target_class
        )

    if skill == "stop_robot":
        return robot.stop_robot()

    if skill == "move_forward_short":
        return robot.move_forward_short()

    if skill == "turn_left_short":
        return robot.turn_left_short()

    if skill == "turn_right_short":
        return robot.turn_right_short()

    if skill == "get_robot_status":
        return robot.get_robot_status()

    return {
        "success": False,
        "skill": "unknown",
        "message": "无法解析该命令",
        "raw_command": command,
        "parsed": parsed
    }


def print_result(result):
    """
    打印任务结果。
    """

    print("\n任务结果：")

    for key, value in result.items():
        print(f"{key}: {value}")


def main():
    """
    统一测试入口。
    """

    print("请选择输入模式：")
    print("1. 键盘输入")
    print("2. 语音输入")

    mode = input("请输入模式编号：").strip()

    if mode not in ("1", "2"):
        print("输入模式无效")
        return

    robot = RobotSkillAPI(
        backend="http"
    )

    try:
        while True:

            if mode == "1":
                command = input("\n请输入任务：").strip()

            else:
                user_input = input(
                    "\n按 Enter 开始语音输入，或输入 exit 退出："
                ).strip()

                if user_input == "exit":
                    command = "exit"
                else:
                    command = listen_once(
                        duration=3
                    ).strip()

            if command == "exit":
                print("退出测试")
                break

            if not command:
                print("未获得有效命令")
                continue

            result = execute_command(
                command,
                robot
            )

            print_result(result)

    except KeyboardInterrupt:
        print("\nCtrl+C退出，执行安全停车")

    finally:
        robot.stop_robot()


if __name__ == "__main__":
    main()
