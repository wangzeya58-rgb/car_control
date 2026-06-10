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


# YOLO 参数
CONF_THRESHOLD = 0.6

# 中间区域范围
CENTER_LEFT_RATIO = 0.3
CENTER_RIGHT_RATIO = 0.7
OVERLAP_RATIO_THRESHOLD = 0.2

# 防抖参数
PERSON_COUNT_LIMIT = 2
NO_PERSON_COUNT_LIMIT = 3

# 雷达参数
SAFE_DISTANCE = 0.1
FRONT_ANGLE_RANGE = 10

# 小车动作参数
ROTATE_SPEED = 0.05

# 打印频率
PRINT_INTERVAL = 1.0


bridge = CvBridge()
model = YOLO("yolov8n.pt")

latest_frame = None
front_distance = None
last_print_time = 0

#圖像數據-----
def image_callback(msg):
    """
    接收 ROS 摄像头图像。
    这里只保存最新一帧图像，不在回调里做 YOLO。
    """
    global latest_frame

    try:
        latest_frame = bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
    except Exception as e:
        print("图像转换失败:", e)

# 雷达数据------
def lidar_callback(msg):
    """
    接收 /scan 雷达数据，计算小车实际前方距离。

    你实测雷达 0° 不是小车前方，
    所以这里把雷达 180° 附近作为小车实际前方。
    """
    global front_distance

    ranges = np.array(msg.ranges)
    ranges = np.where(np.isfinite(ranges), ranges, np.nan)

    angles = msg.angle_min + np.arange(len(ranges)) * msg.angle_increment
    angles_deg = np.degrees(angles)

    front_mask = (
        (angles_deg >= 180 - FRONT_ANGLE_RANGE) |
        (angles_deg <= -180 + FRONT_ANGLE_RANGE)
    )

    front_ranges = ranges[front_mask]
    front_ranges = front_ranges[np.isfinite(front_ranges)]

    # 过滤车体、线材、支架等过近干扰点
    front_ranges = front_ranges[front_ranges > 0.15]

    if len(front_ranges) == 0:
        front_distance = None
        return

    # 用分位数，避免单个噪点影响
    front_distance = float(np.percentile(front_ranges, 20))

# ---根据线性和角速度发布 ROS 控制命令---
def publish_cmd(pub, linear_x, angular_z):
    msg = Twist()
    msg.linear.x = linear_x
    msg.angular.z = angular_z
    pub.publish(msg)


def stop(pub):
    publish_cmd(pub, 0.0, 0.0)


def forward(pub, speed=0.3):
    # 实测：angular.z 负值 = 前进
    publish_cmd(pub, 0.0, -speed)


def backward(pub, speed=0.3):
    # 实测：angular.z 正值 = 后退
    publish_cmd(pub, 0.0, speed)


def rotate_right(pub, speed=0.2):
    # 实测：linear.x 正值 = 右转
    publish_cmd(pub, speed, 0.0)


def rotate_left(pub, speed=0.2):
    # 实测：linear.x 负值 = 左转
    publish_cmd(pub, -speed, 0.0)


def rotate_search(pub):
    # 搜索阶段采用原地右转，方便观察电脑画面
    rotate_right(pub, ROTATE_SPEED)


if __name__ == "__main__":
    print("启动有线融合测试：ROS摄像头 + ROS雷达 + ROS控制")
    print("逻辑：雷达近距离优先停车；中间区域有人停车；否则原地旋转搜索")
    print("按 ESC 退出")

    rospy.init_node("fusion_test_ros_node")

    rospy.Subscriber("/usb_cam/image_raw", Image, image_callback)
    rospy.Subscriber("/scan", LaserScan, lidar_callback)

    # 有线控制话题
    # 如果你的底盘控制话题不是 /cmd_vel，后面只需要改这里
    cmd_pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)

    rate = rospy.Rate(15)

    person_count = 0
    no_person_count = 0
    confirmed_person = False
    car_stopped = True

    stop(cmd_pub)
    time.sleep(0.5)

    while not rospy.is_shutdown():

        if latest_frame is None:
            rate.sleep()
            continue

        frame = latest_frame.copy()

        h, w, _ = frame.shape

        center_left = int(w * CENTER_LEFT_RATIO)
        center_right = int(w * CENTER_RIGHT_RATIO)

        cv2.line(frame, (center_left, 0), (center_left, h), (255, 0, 0), 2)
        cv2.line(frame, (center_right, 0), (center_right, h), (255, 0, 0), 2)

        results = model(frame, verbose=False)

        has_person_center = False
        max_person_conf = 0.0
        max_person_height = 0
        max_person_area = 0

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

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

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

                if label == "person":
                    box_width = x2 - x1

                    overlap_left = max(x1, center_left)
                    overlap_right = min(x2, center_right)
                    overlap_width = max(0, overlap_right - overlap_left)

                    overlap_ratio = overlap_width / box_width if box_width > 0 else 0

                    if overlap_ratio > OVERLAP_RATIO_THRESHOLD:
                        has_person_center = True
                        max_person_conf = max(max_person_conf, conf)

                        person_width = x2 - x1
                        person_height = y2 - y1
                        person_area = person_width * person_height

                        max_person_height = max(max_person_height, person_height)
                        max_person_area = max(max_person_area, person_area)

        # 防抖计数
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

        # 融合控制逻辑
        if front_distance is not None and front_distance < SAFE_DISTANCE:
            stop(cmd_pub)
            car_stopped = True
            control_state = "STOP_LIDAR"

        elif confirmed_person:
            stop(cmd_pub)
            car_stopped = True
            control_state = "STOP_PERSON"

        else:
            rotate_search(cmd_pub)
            car_stopped = False
            control_state = "SEARCH"

        # 画面状态显示
        status_color = (0, 0, 255) if car_stopped else (0, 255, 0)

        cv2.putText(
            frame,
            control_state,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            status_color,
            2
        )

        if front_distance is not None:
            lidar_text = f"Lidar:{front_distance:.2f}m"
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

        if confirmed_person:
            person_text = f"Person H:{max_person_height}px A:{max_person_area}px^2"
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

        cv2.imshow("Fusion ROS Test", frame)

        if cv2.waitKey(1) == 27:
            print("ESC退出，停车")
            stop(cmd_pub)
            break

        rate.sleep()

    stop(cmd_pub)
    cv2.destroyAllWindows()