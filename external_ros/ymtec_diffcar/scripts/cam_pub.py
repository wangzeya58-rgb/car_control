#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import time
import rospy
import cv2
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

def camera_publisher():
    rospy.init_node('usb_cam_publisher', anonymous=True)
    image_pub = rospy.Publisher('/usb_cam/image_raw', Image, queue_size=1)
    bridge = CvBridge()

    cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
    if not cap.isOpened():
        rospy.logerr("❌ 无法打开 /dev/video0")
        return

    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 15)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    rospy.loginfo("✅ 攝像頭已打開：/dev/video0")

    time.sleep(1.0)

    # 丟掉不穩定的前幾鎮
    for _ in range(20):
        try:
            cap.grab()
        except cv2.error:
            pass
        time.sleep(0.02)

    rate = rospy.Rate(15)
    fail_count = 0

    while not rospy.is_shutdown():
        try:
            ret, frame = cap.read()
        except cv2.error as e:
            fail_count += 1
            rospy.logwarn(f"❌ OpenCV 讀幀異常，第 {fail_count} 次: {e}")
            ret, frame = False, None

        if (not ret) or frame is None or frame.size == 0:
            fail_count += 1
            rospy.logwarn(f"❌ 讀取失敗，第 {fail_count} 次")

            if fail_count >= 5:
                rospy.logwarn("⚠️ 連續失敗多次，開始重連攝像頭...")

                try:
                    cap.release()
                except Exception:
                    pass

                time.sleep(1.0)

                cap = cv2.VideoCapture("/dev/video0", cv2.CAP_V4L2)
                if not cap.isOpened():
                    rospy.logerr("❌ 攝像頭重連失敗")
                    rate.sleep()
                    continue

                cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                cap.set(cv2.CAP_PROP_FPS, 15)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

                time.sleep(0.5)
                for _ in range(10):
                    try:
                        cap.grab()
                    except cv2.error:
                        pass
                    time.sleep(0.02)

                rospy.loginfo("✅ 攝像頭重連成功")
                fail_count = 0

            rate.sleep()
            continue

        fail_count = 0

        try:
            msg = bridge.cv2_to_imgmsg(frame, encoding="bgr8")
            msg.header.stamp = rospy.Time.now()
            image_pub.publish(msg)
        except Exception as e:
            rospy.logwarn(f"❌ 發布失敗: {e}")

        rate.sleep()

    cap.release()

if __name__ == '__main__':
    try:
        camera_publisher()
    except rospy.ROSInterruptException:
        pass
