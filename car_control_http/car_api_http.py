#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests

# ESP32 小车 HTTP 地址
CAR_HOST = "192.168.4.1"

# 控制接口
CONTROL_URL = f"http://{CAR_HOST}/control"


def send_control(linear, angular):
    """
    HTTP 控制接口。

    linear:
        前进后退速度

        正值：
            前进

        负值：
            后退

    angular:
        转向速度

        正值：
            左转

        负值：
            右转
    """

    try:

        requests.get(
            CONTROL_URL,
            params={
                "linear": linear,
                "angular": angular
            },
            timeout=0.1
        )

    except Exception as e:

        print("HTTP控制失败:", e)

# 停车
def stop():

    send_control(
        0.0,
        0.0
    )


# 前进
def forward(speed=0.2):

    send_control(
        speed,
        0.0
    )

# 后退
def backward(speed=0.2):

    send_control(
        -speed,
        0.0
    )

# 左转
def rotate_left(speed=0.3):

    send_control(
        0.0,
        speed
    )

# 右转
def rotate_right(speed=0.3):

    send_control(
        0.0,
        -speed
    )

# 搜索
def rotate_search():

    rotate_right(0.2)