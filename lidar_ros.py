#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
import numpy as np
from sensor_msgs.msg import LaserScan
import time


SAFE_DISTANCE = 0.1
FRONT_ANGLE_RANGE = 20

# leida小车实际前方在 180 度附近
LIDAR_FRONT_AT_180 = True

PRINT_INTERVAL = 1.0
last_print_time = 0


def scan_callback(msg):
    global last_print_time

    ranges = np.array(msg.ranges)
    valid_ranges = np.where(np.isfinite(ranges), ranges, np.nan)

    angles = msg.angle_min + np.arange(len(valid_ranges)) * msg.angle_increment
    angles_deg = np.degrees(angles)

    if LIDAR_FRONT_AT_180:
        front_mask = (
            (angles_deg >= 180 - FRONT_ANGLE_RANGE) |
            (angles_deg <= -180 + FRONT_ANGLE_RANGE)
        )
    else:
        front_mask = (
            (angles_deg >= -FRONT_ANGLE_RANGE) &
            (angles_deg <= FRONT_ANGLE_RANGE)
        )

    front_ranges = valid_ranges[front_mask]
    front_ranges = front_ranges[np.isfinite(front_ranges)]

    # 过滤掉太近的干扰点（车体、线材等）
    front_ranges = front_ranges[front_ranges > 0.15]

    now = time.time()

    if now - last_print_time < PRINT_INTERVAL:
        return

    last_print_time = now

    if len(front_ranges) == 0:
        print("前方无有效雷达数据")
        return

    # 取前方范围内的距离的20百分位数，避免偶尔的极端值干扰
    front_distance = float(np.percentile(front_ranges, 20))

    if front_distance < SAFE_DISTANCE:
        print(f"前方障碍过近：{front_distance:.2f} m")
    else:
        print(f"前方安全：{front_distance:.2f} m")


if __name__ == "__main__":
    print("启动 ROS 雷达前方距离检测")
    print("订阅话题：/scan")
    print("小车实际前方：雷达 180° 附近")
    print("按 Ctrl+C 退出")

    rospy.init_node("lidar_ros_node")
    rospy.Subscriber("/scan", LaserScan, scan_callback)

    rospy.spin()