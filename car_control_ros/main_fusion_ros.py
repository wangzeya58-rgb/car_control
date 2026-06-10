#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
from tracemalloc import stop
import cv2
import numpy as np
import rospy
import csv
import os

from sensor_msgs.msg import Image, LaserScan
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
from ultralytics import YOLO

from config import *

from behavior_fusion import fusion_behavior
from vision_yolo_ros import detect_target_info

bridge = CvBridge()

model = YOLO(YOLO_MODEL_PATH)

latest_frame = None
front_distance = None
last_print_time = 0

# 日志系统
LOG_DIR = "logs"
log_file = None
log_writer = None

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

# 主程序
# 主程序
def main():

    global log_file
    global log_writer
    global last_print_time

    print("启动 main_fusion_ros")
    print("功能：")
    print("1. YOLO 中间区域检测")
    print("2. 雷达前方安全检测")
    print("3. ROS 有线控制")
    print("4. 融合决策控制")
    print("按 ESC 退出")

    rospy.init_node("main_fusion_ros_node")

    # 创建日志文件
    os.makedirs(LOG_DIR, exist_ok=True)

    log_path = os.path.join(
        LOG_DIR,
        time.strftime("fusion_log_%Y%m%d_%H%M%S.csv")
    )

    log_file = open(
        log_path,
        "w",
        newline="",
        encoding="utf-8"
    )

    log_writer = csv.writer(log_file)

    log_writer.writerow([
        "time",
        "control_state",
        "car_stopped",
        "confirmed_target",
        "front_distance",
        "target_offset"
    ])

    print("日志文件:", log_path)

    # 摄像头订阅
    rospy.Subscriber(
        IMAGE_TOPIC,
        Image,
        image_callback
    )

    # 雷达订阅
    rospy.Subscriber(
        SCAN_TOPIC,
        LaserScan,
        lidar_callback
    )

    # cmd_vel 发布
    cmd_pub = rospy.Publisher(
        CMD_VEL_TOPIC,
        Twist,
        queue_size=10
    )

    # 安全退出
    def safe_shutdown():

        print("程序退出，执行安全停车")

        for _ in range(10):

            stop(cmd_pub)

            time.sleep(0.05)

    rospy.on_shutdown(safe_shutdown)

    # 主循环频率
    rate = rospy.Rate(MAIN_LOOP_RATE)

    # YOLO 防抖状态
    target_count = 0
    no_target_count = 0

    confirmed_target = False

    try:

        while not rospy.is_shutdown():

            if latest_frame is None:

                rate.sleep()

                continue

            # 复制当前最新画面
            frame = latest_frame.copy()

            # YOLO 目标检测
                # 是否有目标在中间区域
                # 目标偏移量
                # 目标框高度
                # 目标框面积
            vision_result = detect_target_info(
                frame,
                model
            )

            frame = vision_result["frame"]

            has_target_center = vision_result["has_target_center"]

            target_offset = vision_result["target_offset"]

            max_target_conf = vision_result["max_target_conf"]

            max_target_height = vision_result["max_target_height"]

            max_target_area = vision_result["max_target_area"]

            # 连续帧防抖
            if has_target_center:

                target_count += 1

                no_target_count = 0

            else:

                no_target_count += 1

                target_count = 0

            if target_count >= TARGET_COUNT_LIMIT:

                confirmed_target = True

            elif no_target_count >= NO_TARGET_COUNT_LIMIT:

                confirmed_target = False

            # 行为融合决策
            result = fusion_behavior(
                cmd_pub,
                confirmed_target,
                front_distance,
                SAFE_DISTANCE,
                target_offset
            )

            control_state = result["control_state"]

            car_stopped = result["car_stopped"]

            result_front_distance = result["front_distance"]

            result_target_offset = result["target_offset"]

            # CSV日志
            if log_writer is not None:

                log_writer.writerow([
                    time.time(),
                    control_state,
                    car_stopped,
                    confirmed_target,
                    result_front_distance,
                    result_target_offset
                ])

            # 状态颜色
            status_color = (
                (0, 0, 255)
                if car_stopped
                else (0, 255, 0)
            )

            # 显示状态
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
            if result_front_distance is not None:

                lidar_text = (
                    f"Lidar:{result_front_distance:.2f}m"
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

            # 显示目標信息
            if confirmed_target:

                target_text = (
                    f"H:{max_target_height}px "
                    f"A:{max_target_area}px^2"
                )

                cv2.putText(
                    frame,
                    target_text,
                    (20, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

            # 显示 offset
            if result_target_offset is not None:

                offset_text = (
                    f"Offset:{result_target_offset:.2f}"
                )

            else:

                offset_text = "Offset:None"

            cv2.putText(
                frame,
                offset_text,
                (20, 145),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            # 限频打印
            now = time.time()

            if now - last_print_time >= PRINT_INTERVAL:

                print(
                    f"STATE:{control_state} | "
                    f"STOP:{car_stopped} | "
                    f"target:{confirmed_target} | "
                    f"LIDAR:{result_front_distance} | "
                    f"OFFSET:{result_target_offset}"
                )

                last_print_time = now

            cv2.imshow(
                "Main Fusion ROS",
                frame
            )

            # ESC退出
            if cv2.waitKey(1) == 27:

                print("ESC退出")

                break

            rate.sleep()

    except KeyboardInterrupt:

        print("Ctrl+C退出，执行停车")

    finally:

        # 安全停车
        for _ in range(10):

            stop(cmd_pub)

            time.sleep(0.05)

        # 关闭日志
        if log_file is not None:

            log_file.close()

            print("日志已保存")

        cv2.destroyAllWindows()


if __name__ == "__main__":

    main()