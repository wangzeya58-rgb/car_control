#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
HTTP_DIR = PROJECT_ROOT / "car_control_http"

if str(HTTP_DIR) not in sys.path:
    sys.path.insert(0, str(HTTP_DIR))

from car_api_http import (
    stop,
    forward,
    rotate_left,
    rotate_right,
    rotate_search
)

from led_api_http import set_led_color as http_set_led_color



class HttpBackend:
    """
    HTTP 后端适配器。

    作用：
    把 Agent 技能层的动作，
    转换成 HTTP 小车控制动作。
    """

    def set_led_color(self, color):
        """
        设置 HTTP 版本灯带颜色。

        color:
            灯带颜色字符串。

            例如：
                red
                green
                blue
                yellow
                purple
                off
        """

        return http_set_led_color(color)

    def stop(self):
        """
        停止小车。
        """

        stop()

        return {
            "success": True,
            "backend": "http",
            "action": "stop"
        }


    def move_forward_short(self, duration=0.5):
        """
        短时间前进。

        duration:
            前进持续时间，单位：秒。
        """

        forward()

        time.sleep(duration)

        stop()

        return {
            "success": True,
            "backend": "http",
            "action": "move_forward_short",
            "duration": duration
        }


    def turn_left_short(self, duration=0.5):
        """
        短时间左转。
        """

        rotate_left()

        time.sleep(duration)

        stop()

        return {
            "success": True,
            "backend": "http",
            "action": "turn_left_short",
            "duration": duration
        }


    def turn_right_short(self, duration=0.5):
        """
        短时间右转。
        """

        rotate_right()

        time.sleep(duration)

        stop()

        return {
            "success": True,
            "backend": "http",
            "action": "turn_right_short",
            "duration": duration
        }


    def search_motion(self, duration=1.0):
        """
        原地搜索动作。
        """

        rotate_search()

        time.sleep(duration)

        stop()

        return {
            "success": True,
            "backend": "http",
            "action": "search_motion",
            "duration": duration
        }
