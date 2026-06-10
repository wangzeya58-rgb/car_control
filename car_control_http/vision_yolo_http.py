#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2

from config_http import (
    DEFAULT_TARGET_CLASS,
    CONF_THRESHOLD,
    CENTER_LEFT_RATIO,
    CENTER_RIGHT_RATIO,
    OVERLAP_RATIO_THRESHOLD
)


def detect_target_info(
    frame,
    model,
    target_class=DEFAULT_TARGET_CLASS
):

    h, w, _ = frame.shape

    center_left = int(w * CENTER_LEFT_RATIO)
    center_right = int(w * CENTER_RIGHT_RATIO)

    # 绘制中间区域边界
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

    results = model(
        frame,
        verbose=False
    )

    has_target_center = False

    target_offset = None

    best_target_conf = 0.0

    for r in results:

        for box in r.boxes:

            cls_id = int(box.cls[0])

            label = model.names[cls_id]

            conf = float(box.conf[0])

            if conf < CONF_THRESHOLD:
                continue

            x1, y1, x2, y2 = box.xyxy[0]

            x1 = int(x1)
            y1 = int(y1)
            x2 = int(x2)
            y2 = int(y2)

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"{label} {conf:.2f}",
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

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

            if overlap_ratio > OVERLAP_RATIO_THRESHOLD:

                has_target_center = True

                target_center_x  = (x1 + x2) / 2

                image_center_x = w / 2

                current_offset = (
                    target_center_x  - image_center_x
                ) / image_center_x

                if conf > best_target_conf:

                    best_target_conf = conf

                    target_offset = current_offset

    return {
        "frame": frame,
        "has_target_center": has_target_center,
        "target_offset": target_offset,
        "target_class": target_class
    }