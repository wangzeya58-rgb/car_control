#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# ESP32 HTTP 配置
CAR_HOST = "192.168.4.1"
CONTROL_URL = f"http://{CAR_HOST}/control"

HTTP_TIMEOUT = 1.0



# 摄像头配置
CAMERA_SOURCE = "http://192.168.4.1:81/stream"

FRAME_WIDTH = 640
FRAME_HEIGHT = 480



# YOLO 配置---------

# YOLO 模型路径
YOLO_MODEL_PATH = "yolov8n.pt"

# 默认目标类别
# 当前只是程序启动时的默认值

DEFAULT_TARGET_CLASS = "person"

# YOLO target 置信度阈值
CONF_THRESHOLD = 0.4

CENTER_LEFT_RATIO = 0.25
CENTER_RIGHT_RATIO = 0.75 # 中心区域左右边界比例

OVERLAP_RATIO_THRESHOLD = 0.1 # 中心区域重叠比例阈值



# 防抖配置
#檢測到人的連續幀數限制、沒有檢測到人的連續幀數限制
TARGET_COUNT_LIMIT = 1
NO_TARGET_COUNT_LIMIT = 5



# 行为参数
#前進速度、后退速度、转向速度、搜索转向速度 
FORWARD_SPEED = 0.5
BACKWARD_SPEED = 0.5
TURN_SPEED = 0.5
SEARCH_TURN_SPEED = 0.4

# 中心区域死区和释放区
CENTER_DEAD_ZONE = 0.25
CENTER_RELEASE_ZONE = 0.15

SEARCH_DELAY_COUNT = 100



# 主循环配置
MAIN_LOOP_RATE = 30

PRINT_INTERVAL = 1.0



# 日志配置
LOG_DIR = "logs"