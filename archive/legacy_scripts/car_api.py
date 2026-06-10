#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests


CAR_IP = "192.168.4.1"

# 小车控制接口
def send_control(linear, angular):
    """
    小车统一控制接口。

    当前方向映射以网页端逻辑为准：
    前进：linear 为正，angular = 0
    后退：linear 为负，angular = 0
    原地旋转：linear = 0，angular 不为 0
    停止：linear = 0，angular = 0
    """
    try:
        requests.get(
            f"http://{CAR_IP}/control",
            params={
                "linear": linear,
                "angular": angular
            },
            timeout=1
        )
        return True
    except Exception as e:
        print("控制命令发送失败:", e)
        return False

# 基于 send_control 的具体动作函数
def forward(speed=0.2):
    """前进"""
    return send_control(speed, 0.0)


def backward(speed=0.2):
    """后退"""
    return send_control(-speed, 0.0)


def rotate_left(speed=0.25):
    """原地左转/旋转测试"""
    return send_control(0.0, speed)


def rotate_right(speed=0.25):
    """原地右转/旋转测试"""
    return send_control(0.0, -speed)


def stop():
    """停止"""
    return send_control(0.0, 0.0)

# 其他动作函数可以根据需要添加
if __name__ == "__main__":
    print("小车控制接口测试")
    print("1 秒原地旋转，然后停止")

    import time

    rotate_left(0.25)
    time.sleep(1)
    stop()