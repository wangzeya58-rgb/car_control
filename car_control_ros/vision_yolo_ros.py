#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2

from config import (
    DEFAULT_TARGET_CLASS,
    CONF_THRESHOLD,
    CENTER_LEFT_RATIO,
    CENTER_RIGHT_RATIO,
    OVERLAP_RATIO_THRESHOLD
)


def detect_target_info(frame, model, target_class=DEFAULT_TARGET_CLASS):
    """
    YOLO 人体检测模块。

    输入：
        frame:
            OpenCV 图像帧

        model:
            YOLO 模型对象

    输出：
        dict:
            frame: 绘制后的图像
            has_target_center: 当前帧中间区域是否检测到人
            target_offset: 人物中心相对图像中心的偏移
            max_target_conf: 当前帧最高 target 置信度
            max_target_height: target 最大高度
            max_target_area: target 最大面积
    """

    h, w, _ = frame.shape

    center_left = int(w * CENTER_LEFT_RATIO)
    center_right = int(w * CENTER_RIGHT_RATIO)

    # 画中间区域边界
    cv2.line(
        frame,
        (center_left, 0),
        (center_left, h),
        (255, 0, 0),
        2
    )

    cv2.line(
        frame,
        (center_right, 0),
        (center_right, h),
        (255, 0, 0),
        2
    )

    # YOLO 推理
    results = model(
        frame,
        verbose=False
    )

    has_target_center = False

    max_target_conf = 0.0
    max_target_height = 0
    max_target_area = 0

    target_offset = None
    best_target_conf = 0.0

    for r in results:

        for box in r.boxes:

            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            conf = float(box.conf[0])

            # 过滤低置信度目标
            if conf < CONF_THRESHOLD:
                continue

            x1, y1, x2, y2 = box.xyxy[0]

            x1 = int(x1)
            y1 = int(y1)
            x2 = int(x2)
            y2 = int(y2)

            # 绘制检测框
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            text = f"{label} {conf:.2f}"

            cv2.putText(
                frame,
                text,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # 只处理目标类别
            if label != target_class:
                continue

            box_width = x2 - x1

            overlap_left = max(
                x1,
                center_left
            )

            overlap_right = min(
                x2,
                center_right
            )

            overlap_width = max(
                0,
                overlap_right - overlap_left
            )

            overlap_ratio = (
                overlap_width / box_width
                if box_width > 0
                else 0
            )

            # 判断 target 是否进入中间区域
            if overlap_ratio > OVERLAP_RATIO_THRESHOLD:

                has_target_center = True

                max_target_conf = max(
                    max_target_conf,
                    conf
                )

                # 计算人物中心与图像中心偏移
                target_center_x = (x1 + x2) / 2
                image_center_x = w / 2

                current_offset = (
                    target_center_x - image_center_x
                ) / image_center_x

                # 选置信度最高的人作为跟随目标
                if conf > best_target_conf:
                    best_target_conf = conf
                    target_offset = current_offset

                target_width = x2 - x1
                target_height = y2 - y1

                target_area = (
                    target_width *
                    target_height
                )

                max_target_height = max(
                    max_target_height,
                    target_height
                )

                max_target_area = max(
                    max_target_area,
                    target_area
                )

    return {
        "frame": frame,
        "has_target_center": has_target_center,
        "target_offset": target_offset,
        "max_target_conf": max_target_conf,
        "max_target_height": max_target_height,
        "max_target_area": max_target_area
    }