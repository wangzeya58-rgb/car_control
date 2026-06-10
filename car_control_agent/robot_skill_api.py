#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT
    )

from config_agent import (
    DEFAULT_BACKEND,
    DEFAULT_TARGET_CLASS,
    FORWARD_DURATION,
    TURN_DURATION,
    SEARCH_DURATION
)

from backend_http import HttpBackend
from backend_ros import RosBackend
from vision_context import VisionContext
from robot_memory import RobotMemory
from motion.motion_controller import MotionController


class AgentMotionBackendAdapter:
    """
    给 MotionController 提供统一 publish_cmd/stop 接口。

    不修改旧 backend 文件，只在 Agent 侧适配方向映射。
    """

    def __init__(self, backend_type, backend):
        self.backend_type = backend_type
        self.backend = backend

    def publish_cmd(self, linear_x, angular_z):
        if self.backend_type == "http":
            from car_api_http import send_control

            send_control(
                linear_x,
                angular_z
            )
            return True

        if self.backend_type == "ros":
            from car_api_ros import publish_cmd

            publish_cmd(
                self.backend.cmd_pub,
                -angular_z,
                -linear_x
            )
            return True

        return False

    def stop(self):
        return self.backend.stop()


class RobotSkillAPI:
    """
    机器人技能接口层。

    作用：
    1. 给大模型提供统一技能
    2. 隔离大模型和底层 ROS / HTTP 控制
    3. 后续大模型只调用这里，不直接控制电机
    """

    def __init__(self, backend=DEFAULT_BACKEND):
        """
        初始化机器人技能接口。

        backend:
            当前控制后端。

            mock：
                只模拟任务，不真实控制小车。

            http：
                通过 ESP32 HTTP 接口控制小车。

            ros：
                通过 ROS cmd_vel 控制小车。
        """

        self.backend = backend

        self.current_target_class = DEFAULT_TARGET_CLASS

        self.current_mode = "idle"

        self.last_command = None

        self.vision_context = VisionContext()

        self.memory = RobotMemory()

        self.http_backend = None

        self.ros_backend = None

        self.motion_controller = None
        self.motion_backend = None

        if self.backend == "http":
            self.http_backend = HttpBackend()
            self.motion_backend = AgentMotionBackendAdapter(
                "http",
                self.http_backend
            )
            self.motion_controller = MotionController(
                backend_type="http",
                backend=self.motion_backend
            )

        elif self.backend == "ros":
            self.ros_backend = RosBackend()
            self.motion_backend = AgentMotionBackendAdapter(
                "ros",
                self.ros_backend
            )
            self.motion_controller = MotionController(
                backend_type="ros",
                backend=self.motion_backend
            )

    def set_target(self, target_class):
        """
        设置当前目标类别。
        """

        self.current_target_class = target_class

        self.last_command = f"set_target:{target_class}"

        # 更新记忆
        self.memory.update_task(
            skill="set_target",
            target_class=target_class,
            success=True
        )

        return {
            "success": True,
            "skill": "set_target",
            "backend": self.backend,
            "target_class": self.current_target_class,
            "message": f"目标已设置为 {target_class}"
        }

    def follow_target(self, target_class=None):
        """
        设置跟随目标。

        注意：
        当前函数只设置任务状态，
        不直接启动 YOLO 跟随主循环。
        """

        if target_class is not None:
            self.current_target_class = target_class

        self.current_mode = "follow"

        self.last_command = f"follow_target:{self.current_target_class}"

        self.memory.update_task(
            skill="follow_target",
            target_class=self.current_target_class,
            success=True
        )

        return {
            "success": True,
            "skill": "follow_target",
            "backend": self.backend,
            "mode": self.current_mode,
            "target_class": self.current_target_class,
            "message": f"开始跟随 {self.current_target_class}"
        }

    def search_target(self, target_class=None):
        """
        搜索目标。

        当前阶段：
        执行一个短时间搜索动作。
        """

        if target_class is not None:
            self.current_target_class = target_class

        self.current_mode = "search"

        self.last_command = f"search_target:{self.current_target_class}"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.search_rotate(
                duration=SEARCH_DURATION
            )

        #判斷後段是否執行成功
        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="search_target",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "search_target",
            "backend": self.backend,
            "mode": self.current_mode,
            "target_class": self.current_target_class,
            "backend_result": backend_result,
            "message": f"开始搜索 {self.current_target_class}"
        }

    # 停止小车
    def stop_robot(self):

        self.current_mode = "stop"

        self.last_command = "stop_robot"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.stop()

        # 判断后端执行是否成功
        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="stop_robot",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "stop_robot",
            "backend": self.backend,
            "mode": self.current_mode,
            "backend_result": backend_result,
            "message": "机器人已停止"
        }

    #短時間前進
    def move_forward_short(self, duration=FORWARD_DURATION):
      

        self.current_mode = "move_forward"

        self.last_command = "move_forward_short"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.move_forward(
                duration=duration
            )

        # 判斷後段是否執行成功，如果后端返回结果中包含 "success" 字段，则使用该字段的值，否则默认为 True。
        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="move_forward_short",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "move_forward_short",
            "backend": self.backend,
            "mode": self.current_mode,
            "backend_result": backend_result
        }

    def move_backward_short(self, duration=FORWARD_DURATION):
        """
        小车短时间后退。
        """

        self.current_mode = "move_backward"

        self.last_command = "move_backward_short"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.move_backward(
                duration=duration
            )

        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="move_backward_short",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "move_backward_short",
            "backend": self.backend,
            "mode": self.current_mode,
            "backend_result": backend_result
        }

    def turn_left_short(self, duration=TURN_DURATION):
        """
        小车短时间左转。
        """

        self.current_mode = "turn_left"

        self.last_command = "turn_left_short"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.turn_left(
                duration=duration
            )

        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="turn_left_short",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "turn_left_short",
            "backend": self.backend,
            "mode": self.current_mode,
            "backend_result": backend_result
        }

    def turn_right_short(self, duration=TURN_DURATION):
        """
        小车短时间右转。
        """

        self.current_mode = "turn_right"

        self.last_command = "turn_right_short"

        backend_result = None

        if self.motion_controller is not None:
            backend_result = self.motion_controller.turn_right(
                duration=duration
            )

        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="turn_right_short",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": True,
            "skill": "turn_right_short",
            "backend": self.backend,
            "mode": self.current_mode,
            "backend_result": backend_result
        }

    # 更新视觉检测状态
    def update_vision_detection(
        self,
        target_class,
        confidence,
        offset,
        distance=None
    ):
        """
        更新视觉检测状态。
        """

        self.vision_context.update_detection(
            target_class=target_class,
            confidence=confidence,
            offset=offset,
            distance=distance
        )

        return {
            "success": True,
            "message": "视觉状态已更新",
            "vision_context": self.vision_context.to_dict()
        }

    # 标记视觉目标丢失
    def update_vision_lost(self):
        """
        标记视觉目标丢失。
        """

        self.vision_context.target_lost()

        return {
            "success": True,
            "message": "视觉目标已丢失",
            "vision_context": self.vision_context.to_dict()
        }
    
    # 设置灯带颜色
    def set_led_color(self, color):
        """
        设置灯带颜色。

        color:
            red
            green
            blue
            yellow
            purple
            off
        """

        self.current_mode = "led_control"

        self.last_command = f"set_led_color:{color}"

        backend_result = None

        if self.backend == "http":
            backend_result = self.http_backend.set_led_color(
                color
            )

        elif self.backend == "ros":
            backend_result = self.ros_backend.set_led_color(
                color
            )

        success = True

        if backend_result is not None:
            success = backend_result.get("success", True)

        self.memory.update_task(
            skill="set_led_color",
            target_class=self.current_target_class,
            success=success
        )

        return {
            "success": success,
            "skill": "set_led_color",
            "backend": self.backend,
            "mode": self.current_mode,
            "color": color,
            "backend_result": backend_result,
            "message": f"设置灯带颜色为 {color}"
        }

    #獲取當前機器人狀態
    def get_robot_status(self):
        

        return {
            "success": True,
            "backend": self.backend,
            "mode": self.current_mode,
            "target_class": self.current_target_class,
            "last_command": self.last_command,
            "vision_context": self.vision_context.to_dict(),
            "memory": self.memory.to_dict()
        }
