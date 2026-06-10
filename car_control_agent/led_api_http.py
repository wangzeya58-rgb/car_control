#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

from config_agent import (
    LED_CONTROL_URL,
    LED_HTTP_TIMEOUT,
    SUPPORTED_LED_COLORS
)


def set_led_color(color):
    """
    ESP32 WS2812 HTTP 控制接口。

    请求格式：
        http://192.168.4.1/led?color=xxx
    """
    
    # 校验颜色参数
    if color not in SUPPORTED_LED_COLORS:
        return {
            "success": False,
            "backend": "http",
            "action": "set_led_color",
            "color": color,
            "message": "unsupported_led_color"
        }

    # 发送 HTTP 请求控制 LED 灯带
    try:
        response = requests.get(
            LED_CONTROL_URL,
            params={
                "color": color
            },
            timeout=LED_HTTP_TIMEOUT
        )

        response.raise_for_status()

        return {
            "success": True,
            "backend": "http",
            "action": "set_led_color",
            "color": color,
            "url": response.url,
            "status_code": response.status_code,
            "response_text": response.text.strip()
        }

    except Exception as e:
        return {
            "success": False,
            "backend": "http",
            "action": "set_led_color",
            "color": color,
            "message": str(e)
        }
