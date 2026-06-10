#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
backend_ros.py

ROS 后端适配器。

作用：
把 Agent 技能动作，
转换成 ROS 小车控制动作。
"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROS_DIR = PROJECT_ROOT / "car_control_ros"

if str(ROS_DIR) not in sys.path:
    sys.path.insert(0, str(ROS_DIR))

import rospy
from geometry_msgs.msg import Twist
from std_msgs.msg import String

from car_api_ros import (
    stop,
    forward,
    rotate_left,
    rotate_right,
    rotate_search
)


class RosBackend:
    """
    ROS 后端适配器。
    """

    def set_led_color(self, color):
        """
        设置 ROS 版本灯带颜色。

        color:
            灯带颜色字符串。
        """

        try:
            self.led_pub.publish(
                String(
                    data=color
                )
            )

            return {
                "success": True,
                "backend": "ros",
                "action": "set_led_color",
                "color": color,
                "message": (
                    "ROS LED color command published to /led_color. "
                    "已发布 ROS LED 指令，需要底层 LED 节点订阅 /led_color 后才能驱动灯带。"
                )
            }

        except Exception as e:
            return {
                "success": False,
                "backend": "ros",
                "action": "set_led_color",
                "color": color,
                "message": f"ROS LED 指令发布失败: {e}"
            }
    
    def __init__(self):
        """
        初始化 ROS 后端。

        如果当前还没有 ROS 节点，
        就初始化一个 agent_ros_backend_node。
        """

        if not rospy.core.is_initialized():
            rospy.init_node(
                "agent_ros_backend_node",
                anonymous=True
            )

        self.cmd_pub = rospy.Publisher(
            "/cmd_vel",
            Twist,
            queue_size=10
        )

        self.led_pub = rospy.Publisher(
            "/led_color",
            String,
            queue_size=10
        )

        time.sleep(0.5)


    def stop(self):
        """
        停止小车。
        """

        stop(self.cmd_pub)

        return {
            "success": True,
            "backend": "ros",
            "action": "stop"
        }


    def move_forward_short(self, duration=0.5): #保留設置前進持續時間的參數，以便外部未傳輸參數時使用默認值
        """
        短时间前进。

        duration:
            前进持续时间，单位：秒。
        """

        forward(self.cmd_pub)

        time.sleep(duration)

        stop(self.cmd_pub)

        return {
            "success": True,
            "backend": "ros",
            "action": "move_forward_short",
            "duration": duration
        }


    def turn_left_short(self, duration=0.5):
        """
        短时间左转。
        """

        rotate_left(self.cmd_pub)

        time.sleep(duration)

        stop(self.cmd_pub)

        return {
            "success": True,
            "backend": "ros",
            "action": "turn_left_short",
            "duration": duration
        }


    def turn_right_short(self, duration=0.5):
        """
        短时间右转。
        """

        rotate_right(self.cmd_pub)

        time.sleep(duration)

        stop(self.cmd_pub)

        return {
            "success": True,
            "backend": "ros",
            "action": "turn_right_short",
            "duration": duration
        }


    def search_motion(self, duration=1.0):
        """
        原地搜索动作。
        """

        rotate_search(self.cmd_pub)

        time.sleep(duration)

        stop(self.cmd_pub)

        return {
            "success": True,
            "backend": "ros",
            "action": "search_motion",
            "duration": duration
        }
