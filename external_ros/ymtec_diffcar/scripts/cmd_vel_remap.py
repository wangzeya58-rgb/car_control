#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
from geometry_msgs.msg import Twist


class CmdVelRemap:
    def __init__(self):
        rospy.init_node('cmd_vel_remap', anonymous=True)

        # 超时时间，超过这个时间没收到新指令，就自动停车
        self.timeout = rospy.get_param('~timeout', 0.5)

        # 订阅“标准控制指令”
        self.sub = rospy.Subscriber('/cmd_vel_raw', Twist, self.cmd_callback, queue_size=10)

        # 发布到底盘真正使用的话题
        self.pub = rospy.Publisher('/cmd_vel', Twist, queue_size=10)

        self.last_cmd_time = rospy.Time.now()
        self.last_cmd_received = False

        # 定时检查是否超时
        rospy.Timer(rospy.Duration(0.1), self.timer_callback)

        rospy.loginfo("✅ cmd_vel_remap 节点已启动")
        rospy.loginfo("订阅: /cmd_vel_raw")
        rospy.loginfo("发布: /cmd_vel")
        rospy.loginfo("超时自动停车: %.2f 秒", self.timeout)

    def cmd_callback(self, msg):
        """
        标准语义:
            linear.x  -> 前后
            angular.z -> 左右

        设备实际语义:
            linear.x  -> 左右（正=右转，负=左转）
            angular.z -> 前后（正=后退，负=前进）

        所以映射关系:
            device.linear.x  = - standard.angular.z
            device.angular.z = - standard.linear.x
        """
        out = Twist()
        out.linear.x = -msg.angular.z
        out.linear.y = 0.0
        out.linear.z = 0.0

        out.angular.x = 0.0
        out.angular.y = 0.0
        out.angular.z = -msg.linear.x

        self.pub.publish(out)
        self.last_cmd_time = rospy.Time.now()
        self.last_cmd_received = True

    def timer_callback(self, event):
        if not self.last_cmd_received:
            return

        dt = (rospy.Time.now() - self.last_cmd_time).to_sec()
        if dt > self.timeout:
            stop_msg = Twist()
            self.pub.publish(stop_msg)
            self.last_cmd_received = False
            rospy.logwarn("⚠️ 超时未收到新指令，已自动停车")


if __name__ == '__main__':
    try:
        CmdVelRemap()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
