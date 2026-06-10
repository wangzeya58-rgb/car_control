#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# 默认控制后端
# mock：只模拟，不控制小车
# http：无线 HTTP 控制
# ros：ROS 有线控制
DEFAULT_BACKEND = "mock"


# 默认目标类别
# 只是 Agent 启动时的默认目标
# 后续大模型可以动态修改
DEFAULT_TARGET_CLASS = "person"


# 短动作持续时间
# 单位：秒
FORWARD_DURATION = 0.5
TURN_DURATION = 0.5
SEARCH_DURATION = 1.0


# 语音输入设备配置
# None 表示自动选择默认输入设备
# 整数表示固定 sounddevice 输入设备编号，例如：23
VOICE_INPUT_DEVICE = None


# ESP32 WS2812 LED HTTP 配置
LED_HOST = "192.168.4.1"
LED_CONTROL_URL = f"http://{LED_HOST}/led"
LED_HTTP_TIMEOUT = 1.0


# 支持的灯带颜色
SUPPORTED_LED_COLORS = (
    "red",
    "green",
    "blue",
    "yellow",
    "purple",
    "off"
)


# 是否启用大模型
ENABLE_LLM = True



# 大模型 API 地址
# 这里使用 QWEN 格式
LLM_API_URL = (
    "https://dashscope.aliyuncs.com/"
    "compatible-mode/v1/chat/completions"
)

# 大模型 API Key
# 先留空，后面填你自己的 key
LLM_API_KEY = "sk-9bd6ff1180284e41acbf4ac7d8c198ed"


# 大模型名称
LLM_MODEL_NAME = "qwen-plus"


# 大模型请求超时时间
LLM_TIMEOUT = 10
