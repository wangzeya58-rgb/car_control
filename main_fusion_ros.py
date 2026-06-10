#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import cv2
import numpy as np
import rospy

from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
from ultralytics import YOLO

from config import *

from behavior_fusion import fusion_behavior


bridge = CvBridge()

model = YOLO(YOLO_MODEL_PATH)

latest_frame = None
front_distance = None
last_print_time = 0


def image_callback(msg):
    """
    ROS 摄像头图像回调。
    """

    global latest_frame

    try:
        latest_frame = bridge.imgmsg_to_cv2(
            msg,
            desired_encoding="bgr8"
        )

    except Exception as e:
        print("图像转换失败:", e)


def lidar_callback(msg):
    """
    ROS 雷达回调。
    计算小车实际前方距离。
    """

    global front_distance

    ranges = np.array(msg.ranges)

    ranges = np.where(
        np.isfinite(ranges),
        ranges,
        np.nan
    )

    angles = (
        msg.angle_min +
        np.arange(len(ranges)) *
        msg.angle_increment
    )

    angles_deg = np.degrees(angles)

    front_mask = (
        (angles_deg >= 180 - FRONT_ANGLE_RANGE) |
        (angles_deg <= -180 + FRONT_ANGLE_RANGE)
    )

    front_ranges = ranges[front_mask]

    front_ranges = front_ranges[
        np.isfinite(front_ranges)
    ]

    # 过滤车体、线材等过近干扰
    front_ranges = front_ranges[
        front_ranges > LIDAR_MIN_VALID_DISTANCE
    ]

    if len(front_ranges) == 0:
        front_distance = None
        return

    # 使用分位数而不是最小值
    front_distance = float(
        np.percentile(
            front_ranges,
            LIDAR_PERCENTILE
        )
    )


if __name__ == "__main__":

    print("启动 main_fusion_ros")
    print("功能：")
    print("1. YOLO 中间区域检测")
    print("2. 雷达前方安全检测")
    print("3. ROS 有线控制")
    print("4. 融合决策控制")
    print("按 ESC 退出")

    rospy.init_node("main_fusion_ros_node")

    rospy.Subscriber(
        IMAGE_TOPIC,
        Image,
        image_callback
    )

    rospy.Subscriber(
        SCAN_TOPIC,
        LaserScan,
        lidar_callback
    )

    cmd_pub = rospy.Publisher(
        CMD_VEL_TOPIC,
        Twist,
        queue_size=10
    )

    rate = rospy.Rate(15)

    # YOLO 防抖状态
    person_count = 0
    no_person_count = 0

    confirmed_person = False

    while not rospy.is_shutdown():

        if latest_frame is None:
            rate.sleep()
            continue

        frame = latest_frame.copy()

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

        has_person_center = False

        max_person_conf = 0.0
        max_person_height = 0
        max_person_area = 0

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

                # 只处理 person
                if label == "person":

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

                    # 判断是否进入中间区域
                    if overlap_ratio > OVERLAP_RATIO_THRESHOLD:

                        has_person_center = True

                        max_person_conf = max(
                            max_person_conf,
                            conf
                        )

                        person_width = x2 - x1
                        person_height = y2 - y1

                        person_area = (
                            person_width *
                            person_height
                        )

                        max_person_height = max(
                            max_person_height,
                            person_height
                        )

                        max_person_area = max(
                            max_person_area,
                            person_area
                        )

        # 防抖
        if has_person_center:

            person_count += 1
            no_person_count = 0

        else:

            no_person_count += 1
            person_count = 0

        if person_count >= PERSON_COUNT_LIMIT:
            confirmed_person = True

        elif no_person_count >= NO_PERSON_COUNT_LIMIT:
            confirmed_person = False

        # 调用融合行为决策
        result = fusion_behavior(
            cmd_pub,
            confirmed_person,
            front_distance,
            SAFE_DISTANCE
        )

        control_state = result["control_state"]

        car_stopped = result["car_stopped"]

        # 状态颜色 
        status_color = (
            (0, 0, 255)
            if car_stopped
            else (0, 255, 0)
        )

        # 显示控制状态
        cv2.putText(
            frame,
            control_state,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            status_color,
            2
        )

        # 显示雷达距离
        if front_distance is not None:

            lidar_text = (
                f"Lidar:{front_distance:.2f}m"
            )

        else:

            lidar_text = "Lidar:None"

        cv2.putText(
            frame,
            lidar_text,
            (20, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

        # 显示人物信息
        if confirmed_person:

            person_text = (
                f"H:{max_person_height}px "
                f"A:{max_person_area}px^2"
            )

            cv2.putText(
                frame,
                person_text,
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        # 限频打印
        now = time.time()

        if now - last_print_time >= PRINT_INTERVAL:

            print(
                f"状态:{control_state} | "
                f"中间有人:{confirmed_person} | "
                f"雷达距离:{front_distance}"
            )

            last_print_time = now

        cv2.imshow(
            "Main Fusion ROS",
            frame
        )

        # ESC 退出
        if cv2.waitKey(1) == 27:

            print("ESC退出")

            break

        rate.sleep()

    cv2.destroyAllWindows()