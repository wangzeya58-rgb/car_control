#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from config_agent import DEFAULT_TARGET_CLASS

from robot_skill_api import RobotSkillAPI
from llm_command_parser import parse_llm_command
from voice_input import listen_once


def parse_command(command, robot):
    """
    解析任务命令。

    command:
        用户输入字符串。

    robot:
        RobotSkillAPI 对象。
    """

    robot_status = robot.get_robot_status()

    parsed = parse_llm_command(
        command,
        robot_status,
        use_llm=True
    )

    skill = parsed.get("skill")

    target_class = parsed.get("target_class")

    # 设置 LED 颜色
    if skill == "set_led_color":

        color = parsed.get("color")

        return robot.set_led_color(
            color
        )
    
    #跟隨目標
    if skill == "follow_target":

        return robot.follow_target(
            target_class
        )

    #搜索目標
    if skill == "search_target":

        return robot.search_target(
            target_class
        )

    #停止小车
    if skill == "stop_robot":

        return robot.stop_robot()

    # 前进一步
    if skill == "move_forward_short":

        return robot.move_forward_short()

    # 左转
    if skill == "turn_left_short":

        return robot.turn_left_short()

    # 右转
    if skill == "turn_right_short":

        return robot.turn_right_short()

    # 获取机器人状态
    if skill == "get_robot_status":

        return robot.get_robot_status()


    else:

        return {
            "success": False,
            "skill": "unknown",
            "message": "无法解析该命令",
            "raw_command": command,
            "parsed": parsed
        }


def main():
    """
    主程序。
    """

    print("启动 main_agent_ros")
    print("当前：自然语言 ROS Agent（Qwen优先，失败后本地规则解析）")
    print("输入示例：")
    print("跟着人")
    print("找瓶子")
    print("往前走")
    print("左转")
    print("右转")
    print("停止")
    print("状态")
    print("输入 exit 退出")
    print()
    print("请选择输入模式：")
    print("1. 键盘输入")
    print("2. 语音输入")

    input_mode = input("请输入模式编号：").strip()

    if input_mode not in ("1", "2"):
        print("输入模式无效")
        return

    robot = RobotSkillAPI(
        backend="ros"
    )

    try:
        while True:

            if input_mode == "1":
                command = input("\n请输入任务：").strip()

            else:
                user_input = input(
                    "\n按 Enter 开始语音输入，或输入 exit 退出："
                ).strip()

                if user_input == "exit":
                    command = "exit"
                else:
                    command = listen_once(
                        duration=5
                    ).strip()

            if command == "exit":

                print("退出 main_agent")

                break

            if not command:

                print("未获得有效命令")

                continue

            result = parse_command(
                command,
                robot
            )

            print("\n任务结果：")

            for k, v in result.items():

                print(f"{k}: {v}")

    except KeyboardInterrupt:

        print("\nCtrl+C退出，执行安全停车")

    finally:

        robot.stop_robot()


if __name__ == "__main__":

    main()
