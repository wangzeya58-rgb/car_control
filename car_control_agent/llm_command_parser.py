#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from config_agent import (
    ENABLE_LLM,
    SUPPORTED_LED_COLORS
)

from llm_api_client import call_llm_for_command


VALID_SKILLS = [
    "follow_target",
    "search_target",
    "stop_robot",
    "move_forward_short",
    "turn_left_short",
    "turn_right_short",
    "get_robot_status",
    "set_led_color",
    "unknown"
]


def validate_llm_result(result):
    """
    校验大模型返回结果。
    """

    #
    if not isinstance(result, dict):
        return {
            "skill": "unknown",
            "error": "result_not_dict"
        }

    if "skill" not in result:
        return {
            "skill": "unknown",
            "error": "missing_skill"
        }

    skill = result["skill"]

    if skill not in VALID_SKILLS:
        return {
            "skill": "unknown",
            "error": "invalid_skill",
            "invalid_skill": skill
        }

    if skill in ["follow_target", "search_target"]:
        if "target_class" not in result:
            result["target_class"] = "person"

    if skill == "set_led_color":
        color = result.get("color")

        if color not in SUPPORTED_LED_COLORS:
            return {
                "skill": "unknown",
                "error": "invalid_led_color",
                "invalid_color": color
            }

    return result


def parse_by_rules(command):

    command = command.lower()

    # =========================
    # LED 控制
    # =========================

    if (
        "红灯" in command
        or "红色" in command
        or "紅燈" in command
        or "紅色" in command
        or "red" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "red"
        }

    if (
        "绿灯" in command
        or "绿色" in command
        or "綠燈" in command
        or "綠色" in command
        or "green" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "green"
        }

    if (
        "蓝灯" in command
        or "蓝色" in command
        or "藍燈" in command
        or "藍色" in command
        or "blue" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "blue"
        }

    if (
        "黄灯" in command
        or "黄色" in command
        or "黃燈" in command
        or "黃色" in command
        or "yellow" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "yellow"
        }

    if (
        "紫灯" in command
        or "紫色" in command
        or "紫燈" in command
        or "purple" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "purple"
        }

    if (
        "关灯" in command
        or "灯关掉" in command
        or "關燈" in command
        or "燈關掉" in command
        or "off" in command
    ):
        return {
            "skill": "set_led_color",
            "color": "off"
        }

    # =========================
    # 基础运动
    # =========================

    if (
        "stop" in command
        or "停" in command
        or "停止" in command
        or "别动" in command
    ):
        return {
            "skill": "stop_robot"
        }

    if (
        "forward" in command
        or "前进" in command
        or "往前" in command
        or "向前" in command
    ):
        return {
            "skill": "move_forward_short"
        }

    if (
        "left" in command
        or "左转" in command
        or "向左" in command
    ):
        return {
            "skill": "turn_left_short"
        }

    if (
        "right" in command
        or "右转" in command
        or "向右" in command
    ):
        return {
            "skill": "turn_right_short"
        }

    # =========================
    # 搜索目标
    # =========================

    if (
        "search" in command
        or "找" in command
        or "寻找" in command
        or "搜索" in command
    ):
        target_class = extract_target_class(command)

        return {
            "skill": "search_target",
            "target_class": target_class
        }

    # =========================
    # 跟随目标
    # =========================

    if (
        "follow" in command
        or "跟随" in command
        or "跟着" in command
        or "追踪" in command
    ):
        target_class = extract_target_class(command)

        return {
            "skill": "follow_target",
            "target_class": target_class
        }

    # =========================
    # 状态查询
    # =========================

    if (
        "status" in command
        or "状态" in command
    ):
        return {
            "skill": "get_robot_status"
        }

    return {
        "skill": "unknown",
        "raw_command": command
    }


def parse_llm_command(command, robot_status=None, use_llm=True):
    """
    将自然语言命令解析成标准技能指令。

    ENABLE_LLM=True 且 use_llm=True 时优先调用大模型；
    大模型失败或返回不可执行结果时自动降级到本地规则。
    """

    if ENABLE_LLM and use_llm:

        try:

            llm_result = call_llm_for_command(
                command,
                robot_status
            )

            validated_result = validate_llm_result(
                llm_result
            )

            if (
                validated_result.get("skill")
                != "unknown"
                and "error" not in validated_result
            ):
                return validated_result

            print(
                "LLM解析失败，自动切换到本地规则解析"
            )

        except Exception as e:

            print(
                "LLM解析失败，自动切换到本地规则解析"
            )

    return parse_by_rules(command)


def extract_target_class(command):
    """
    从自然语言里提取目标类别。
    """

    if (
        "person" in command
        or "人" in command
        or "人体" in command
        or "行人" in command
    ):
        return "person"

    if (
        "bottle" in command
        or "瓶子" in command
        or "水瓶" in command
    ):
        return "bottle"

    if (
        "chair" in command
        or "椅子" in command
    ):
        return "chair"

    if (
        "backpack" in command
        or "背包" in command
        or "书包" in command
    ):
        return "backpack"

    if (
        "cup" in command
        or "杯子" in command
    ):
        return "cup"

    return "person"
