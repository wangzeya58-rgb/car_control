#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
agent_state.py

Agent统一状态整理模块。

作用：
把 RobotSkillAPI 返回的完整状态，
整理成前端、语音、灯带模块更容易读取的状态格式。
"""


def build_agent_state(robot_status):
    """
    构建统一 Agent 状态。

    robot_status:
        RobotSkillAPI.get_robot_status() 返回的原始状态。
    """

    vision_context = robot_status.get(
        "vision_context",
        {}
    )

    memory = robot_status.get(
        "memory",
        {}
    )

    state = {
        "backend": robot_status.get("backend"),
        "mode": robot_status.get("mode"),
        "target_class": robot_status.get("target_class"),
        "last_command": robot_status.get("last_command"),

        "target_detected": vision_context.get("target_detected"),
        "vision_target_class": vision_context.get("target_class"),
        "target_confidence": vision_context.get("target_confidence"),
        "target_offset": vision_context.get("target_offset"),
        "target_distance": vision_context.get("target_distance"),

        "current_task": memory.get("current_task"),
        "current_target": memory.get("current_target"),
        "last_skill": memory.get("last_skill"),
        "last_success_skill": memory.get("last_success_skill"),
        "failed_count": memory.get("failed_count"),
        "recent_history": memory.get("recent_history")
    }

    return state


def print_agent_state(agent_state):
    """
    打印 Agent 状态。
    """

    print("\nAgent状态：")

    print(f"backend: {agent_state.get('backend')}")

    print(f"mode: {agent_state.get('mode')}")

    print(f"target_class: {agent_state.get('target_class')}")

    print(f"target_detected: {agent_state.get('target_detected')}")

    print(f"target_offset: {agent_state.get('target_offset')}")

    print(f"target_distance: {agent_state.get('target_distance')}")

    print(f"current_task: {agent_state.get('current_task')}")

    print(f"current_target: {agent_state.get('current_target')}")

    print(f"failed_count: {agent_state.get('failed_count')}")