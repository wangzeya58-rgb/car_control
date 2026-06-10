#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
import time
from geometry_msgs.msg import Twist


def send(pub, linear, angular, duration=2.0):
    """
    发送一段时间的 ROS Twist 控制
    """

    msg = Twist()
    msg.linear.x = linear
    msg.angular.z = angular

    print(f"发送控制: linear.x={linear}, angular.z={angular}")

    start = time.time()

    while time.time() - start < duration:
        pub.publish(msg)
        time.sleep(0.05)

    # 停车
    msg.linear.x = 0.0
    msg.angular.z = 0.0
    pub.publish(msg)

    print("停止")
    time.sleep(1)


if __name__ == "__main__":

    rospy.init_node("ros_control_test_node")

    # 当前测试发布到 /cmd_vel
    pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)

    # 等待 publisher 建立
    time.sleep(1)

    print("开始 ROS 控制测试")

    # 测试1
    send(pub, 0.2, 0.0)

    # 测试2
    send(pub, -0.2, 0.0)

    # 测试3
    send(pub, 0.0, 0.3)

    # 测试4
    send(pub, 0.0, -0.3)

    print("测试结束")