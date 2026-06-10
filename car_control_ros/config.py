#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# YOLO 参数
YOLO_MODEL_PATH = "yolov8n.pt"
DEFAULT_TARGET_CLASS = "person"
CONF_THRESHOLD = 0.6

# 图像中间区域参数
CENTER_LEFT_RATIO = 0.3
CENTER_RIGHT_RATIO = 0.7
OVERLAP_RATIO_THRESHOLD = 0.2

# 防抖参数
TARGET_COUNT_LIMIT = 2
NO_TARGET_COUNT_LIMIT = 3

# 雷达参数
SAFE_DISTANCE = 0.2 # 安全距离，单位为米
FRONT_ANGLE_RANGE = 10 # 前方角度范围，单位为度
LIDAR_MIN_VALID_DISTANCE = 0.15 # 雷达最小有效距离，单位为米
LIDAR_PERCENTILE = 20 # 雷达距离分位数

# ROS 话题
IMAGE_TOPIC = "/usb_cam/image_raw"
SCAN_TOPIC = "/scan"
CMD_VEL_TOPIC = "/cmd_vel"

# 控制参数
ROTATE_SPEED = 0.05
FORWARD_SPEED = 0.1
BACKWARD_SPEED = 0.3

# 跟随行为参数
CENTER_DEAD_ZONE = 0.25 # 人物偏移死区，单位为图像宽度比例 在 -0.25 到 0.25 之间认为在中间
CENTER_RELEASE_ZONE = 0.15 # 人物偏移回中死区，单位为图像宽度比例 超过 0.25 才开始转 回到 0.15 内才认为回正
FOLLOW_DISTANCE = 0.4 # 跟随距离，单位为米
FOLLOW_RELEASE_DISTANCE = 0.25 # 跟随回正距离，单位为米 距离超过 0.4 开始跟随 回到 0.25 内认为安全
FOLLOW_SPEED = 0.1

# 主循环频率
MAIN_LOOP_RATE = 15

# 打印频率
PRINT_INTERVAL = 1.0

# 安全停车参数
STOP_REPEAT_COUNT = 10
STOP_REPEAT_INTERVAL = 0.05

# 搜索延迟计数 等待時長為 SEARCH_DELAY_COUNT / MAIN_LOOP_RATE 秒
SEARCH_DELAY_COUNT = 100