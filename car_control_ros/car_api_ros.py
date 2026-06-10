#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from geometry_msgs.msg import Twist
from config import ROTATE_SPEED, FORWARD_SPEED, BACKWARD_SPEED



def publish_cmd(pub, linear_x, angular_z):
    """
    ROS 有线控制底层接口。

    pub:
        /cmd_vel 发布器

    linear_x:
        实测：正值右转，负值左转

    angular_z:
        实测：负值前进，正值后退
    """
    msg = Twist()
    msg.linear.x = linear_x
    msg.angular.z = angular_z
    pub.publish(msg)

# 控制命令封装，方便行为层调用----------
#停車
def stop(pub):
    publish_cmd(pub, 0.0, 0.0)

# 前进
def forward(pub, speed=FORWARD_SPEED):
    publish_cmd(pub, 0.0, -speed)

# 后退
def backward(pub, speed=BACKWARD_SPEED):
    publish_cmd(pub, 0.0, speed)

# 右转
def rotate_right(pub, speed=ROTATE_SPEED):
    publish_cmd(pub, speed, 0.0)

# 左转
def rotate_left(pub, speed=ROTATE_SPEED):
    publish_cmd(pub, -speed, 0.0)

# 原地搜索（右转）
def rotate_search(pub):
    rotate_right(pub, ROTATE_SPEED)