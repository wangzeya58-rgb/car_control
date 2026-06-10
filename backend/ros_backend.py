#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ROS 后端适配层。

这个模块只负责把通用运动命令发布到 ROS `/cmd_vel`。
它不负责巡线状态机、路径识别、速度规划或 Agent Skill。
"""

from geometry_msgs.msg import Twist


class RosBackend:
    """
    ROS 底盘控制后端。

    当前小车的方向映射来自项目实车测试结果：

    - linear.x > 0：右转
    - linear.x < 0：左转
    - angular.z < 0：前进
    - angular.z > 0：后退

    这不是标准 ROS 移动机器人常见映射。
    标准 ROS 通常使用 linear.x 表示前进、angular.z 表示旋转。
    但当前底盘中间经过了 `cmd_vel_remap` 或底层控制映射，
    实测结果是 linear.x 控制左右转向，angular.z 控制前后运动。

    因此这里保留当前项目已验证的历史映射，不在 backend 层修正。
    """

    def __init__(self, cmd_pub=None):
        self.cmd_pub = cmd_pub

    def set_publisher(self, cmd_pub):
        """
        设置 ROS Publisher。

        通常由 ROS 节点创建：
            rospy.Publisher("/cmd_vel", Twist, queue_size=1)
        然后传入这里。
        """

        self.cmd_pub = cmd_pub

    def publish_cmd(self, linear_x, angular_z):
        """
        发布底盘速度命令。

        参数名称沿用 ROS Twist 字段：
            linear_x -> msg.linear.x
            angular_z -> msg.angular.z

        实际含义按当前小车历史映射解释：
            linear_x 控制左右转向
            angular_z 控制前后运动
        """

        if self.cmd_pub is None:
            print("RosBackend: publisher 未设置，无法发布 /cmd_vel")
            return False

        msg = Twist()
        msg.linear.x = linear_x
        msg.angular.z = angular_z
        self.cmd_pub.publish(msg)
        return True

    def stop(self):
        """
        停止小车。
        """

        return self.publish_cmd(
            0.0,
            0.0
        )
