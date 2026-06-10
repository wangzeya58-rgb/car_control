#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
vision_context.py

视觉上下文管理。

作用：

统一保存：
1. 当前目标
2. 检测状态
3. 目标偏移
4. 距离
5. 最近检测时间
"""

import time


class VisionContext:

    def __init__(self):

        self.reset()

    def reset(self):
        """
        重置视觉上下文。
        """

        self.target_detected = False

        self.target_class = None

        self.target_confidence = 0.0

        self.target_offset = 0.0

        self.target_distance = None

        self.last_seen_time = None

        self.last_update_time = time.time()

    def update_detection(
        self,
        target_class,
        confidence,
        offset,
        distance=None
    ):
        """
        更新目标检测结果。

        参数：

        target_class:
            检测类别。

        confidence:
            YOLO置信度。

        offset:
            目标中心偏移。

        distance:
            目标距离。
        """

        self.target_detected = True

        self.target_class = target_class

        self.target_confidence = confidence

        self.target_offset = offset

        self.target_distance = distance

        self.last_seen_time = time.time()

        self.last_update_time = time.time()

    def target_lost(self):
        """
        标记目标丢失。
        """

        self.target_detected = False

        self.last_update_time = time.time()

    def to_dict(self):
        """
        转换为标准字典。
        """

        return {
            "target_detected": self.target_detected,
            "target_class": self.target_class,
            "target_confidence": self.target_confidence,
            "target_offset": self.target_offset,
            "target_distance": self.target_distance,
            "last_seen_time": self.last_seen_time,
            "last_update_time": self.last_update_time
        }