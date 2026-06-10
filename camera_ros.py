#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


# 创建 ROS → OpenCV 转换工具
bridge = CvBridge()


def image_callback(msg):
    """
    当 ROS 收到一帧图像时，会自动调用这个函数
    msg 就是 /usb_cam/image_raw 话题里的图像数据
    """
    try:
        # ROS图像 → OpenCV图像
        frame = bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        # 显示图像窗口
        cv2.imshow("ROS Camera", frame)

        # 检测键盘输入（ESC退出）
        if cv2.waitKey(1) == 27:
            rospy.signal_shutdown("ESC pressed")

    except Exception as e:
        print("图像转换失败:", e)

# 測試ROS摄像头订阅和显示功能
if __name__ == "__main__":
    # 初始化ROS节点
    rospy.init_node("camera_ros_node")

    print("订阅图像话题: /usb_cam/image_raw")

    # 订阅摄像头话题
    rospy.Subscriber("/usb_cam/image_raw", Image, image_callback)

    print("ROS 摄像头测试启动，按 ESC 退出")

    # 进入循环等待
    rospy.spin()

    # 程序结束后关闭窗口
    cv2.destroyAllWindows()