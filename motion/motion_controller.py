#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
通用底盘运动控制层。

第一版只提供最小可复用运动工具：
- backend 发布框架
- HTTP 后端预留
- steering 平滑
- offset + curve_score 连续转向计算

注意：
这里暂时不迁移巡线中的 PASS_CURVE、START_ALIGN、RECENTER 等复杂逻辑。
这些状态机后续再逐步拆出。
"""

import time

from geometry_msgs.msg import Twist


STEERING_SMOOTHING_ALPHA = 0.78
STEERING_NEAR_GAIN = 0.022
STEERING_CURVE_GAIN = 0.018
STEERING_MAX_TURN_SPEED = 0.045
DEFAULT_FORWARD_SPEED = 0.1
DEFAULT_BACKWARD_SPEED = 0.3
DEFAULT_TURN_SPEED = 0.05
DEFAULT_SEARCH_TURN_SPEED = 0.05


class MotionController:
    """
    通用运动控制器。

    backend_type:
        "ros"  使用 ROS Publisher 发布 geometry_msgs/Twist。
        "http" 预留 HTTP 控制接口，第一版不实际请求 ESP32。

    cmd_pub:
        ROS 模式下可选的 publisher，由具体 backend / adapter 决定发布 topic。
    """

    def __init__(
        self,
        backend_type="ros",
        cmd_pub=None,
        backend=None,
        steering_near_gain=None,
        steering_curve_gain=None,
        steering_max_turn_speed=None,
        steering_smoothing_alpha=None,
        default_forward_speed=DEFAULT_FORWARD_SPEED,
        default_backward_speed=DEFAULT_BACKWARD_SPEED,
        default_turn_speed=DEFAULT_TURN_SPEED,
        default_search_turn_speed=DEFAULT_SEARCH_TURN_SPEED
    ):
        self.backend_type = backend_type
        self.cmd_pub = cmd_pub
        self.backend = backend
        self.default_forward_speed = default_forward_speed
        self.default_backward_speed = default_backward_speed
        self.default_turn_speed = default_turn_speed
        self.default_search_turn_speed = default_search_turn_speed
        self.steering_near_gain = (
            STEERING_NEAR_GAIN
            if steering_near_gain is None
            else steering_near_gain
        )
        self.steering_curve_gain = (
            STEERING_CURVE_GAIN
            if steering_curve_gain is None
            else steering_curve_gain
        )
        self.steering_max_turn_speed = (
            STEERING_MAX_TURN_SPEED
            if steering_max_turn_speed is None
            else steering_max_turn_speed
        )
        self.steering_smoothing_alpha = (
            STEERING_SMOOTHING_ALPHA
            if steering_smoothing_alpha is None
            else steering_smoothing_alpha
        )
        self.previous_smoothed_turn_speed = 0.0

    def set_backend(self, backend):
        """
        设置底层通信 backend。

        backend 只负责把运动命令发送到真实硬件或通信接口。
        MotionController 负责计算运动命令，不直接关心 ROS / HTTP 细节。
        """

        self.backend = backend

    def set_ros_publisher(self, cmd_pub):
        """
        设置 ROS publisher。

        用于 ROS 节点初始化后再注入 publisher。
        """

        self.cmd_pub = cmd_pub

    def publish_cmd(self, linear_x, angular_z):
        """
        发布底盘速度命令。

        MotionController 使用封装层运动语义：
            linear_x > 0   前进
            linear_x < 0   后退
            angular_z > 0  左转
            angular_z < 0  右转

        底层 topic / 设备 raw 轴映射由 backend、adapter 或 launch remap 处理。
        MotionController 不直接关心具体设备 raw 轴。
        """

        if self.backend is None:
            print("MotionController: backend 未设置，无法发布运动命令")
            return False

        return self.backend.publish_cmd(
            linear_x,
            angular_z
        )

    def stop(self):
        """
        停止小车。
        """

        self.reset_steering_smoothing()

        if self.backend is None:
            print("MotionController: backend 未设置，无法停车")
            return False

        return self.backend.stop()

    def _run_timed_motion(self, linear_x, angular_z, duration):
        """
        运行一个短时间运动，并保证结束时停车。
        """

        motion_result = None
        stop_result = None
        publish_interval = 0.1

        try:
            start_time = time.time()

            while True:
                motion_result = self.publish_cmd(
                    linear_x,
                    angular_z
                )

                elapsed = time.time() - start_time

                if elapsed >= duration:
                    break

                time.sleep(
                    min(
                        publish_interval,
                        max(
                            0.0,
                            duration - elapsed
                        )
                    )
                )
        finally:
            stop_result = self.stop()

        return {
            "success": self._result_success(motion_result)
            and self._result_success(stop_result),
            "action": "timed_motion",
            "linear_x": linear_x,
            "angular_z": angular_z,
            "duration": duration,
            "motion_result": motion_result,
            "stop_result": stop_result
        }

    def move_forward(self, duration, speed=None):
        """
        按封装层方向映射执行短时间前进。
        """

        if speed is None:
            speed = self.default_forward_speed

        return self._run_timed_motion(
            abs(speed),
            0.0,
            duration
        )

    def move_backward(self, duration, speed=None):
        """
        按封装层方向映射执行短时间后退。
        """

        if speed is None:
            speed = self.default_backward_speed

        return self._run_timed_motion(
            -abs(speed),
            0.0,
            duration
        )

    def turn_left(self, duration, speed=None):
        """
        按封装层方向映射执行短时间左转。
        """

        if speed is None:
            speed = self.default_turn_speed

        return self._run_timed_motion(
            0.0,
            abs(speed),
            duration
        )

    def turn_right(self, duration, speed=None):
        """
        按封装层方向映射执行短时间右转。
        """

        if speed is None:
            speed = self.default_turn_speed

        return self._run_timed_motion(
            0.0,
            -abs(speed),
            duration
        )

    def search_rotate(self, duration=1.0, speed=None):
        """
        按封装层方向映射执行目标搜索旋转。

        当前搜索方向保持旧 backend.search_motion() 的右转行为。
        """

        if speed is None:
            speed = self.default_search_turn_speed

        return self._run_timed_motion(
            0.0,
            -abs(speed),
            duration
        )

    def _result_success(self, result):
        if isinstance(result, dict):
            return result.get("success", True)

        if result is None:
            return True

        return bool(result)

    def smooth_steering(self, target_turn_speed):
        """
        对转向速度做一阶低通滤波。

        作用：
            避免每一帧 steering 直接跳变到底盘。

        公式：
            smoothed = alpha * previous + (1 - alpha) * target
        """

        smoothed_turn_speed = (
            self.steering_smoothing_alpha * self.previous_smoothed_turn_speed
            + (1.0 - self.steering_smoothing_alpha) * target_turn_speed
        )
        self.previous_smoothed_turn_speed = smoothed_turn_speed

        return smoothed_turn_speed

    def reset_steering_smoothing(self):
        """
        清空 steering 平滑状态。

        一般在停车、丢线、退出程序时调用。
        """

        self.previous_smoothed_turn_speed = 0.0

    def compute_steering(self, offset, curve_score=0.0):
        """
        根据近处偏移和远处弯道趋势计算连续 steering。

        offset:
            近处路径点相对中心的偏移。

        curve_score:
            远处路径趋势，通常来自 far_offset - near_offset。

        返回：
            已限幅的 turn_speed。
        """

        if offset is None:
            offset = 0.0

        if curve_score is None:
            curve_score = 0.0

        turn_speed = (
            self.steering_near_gain * offset
            + self.steering_curve_gain * curve_score
        )

        if turn_speed > self.steering_max_turn_speed:
            return self.steering_max_turn_speed

        if turn_speed < -self.steering_max_turn_speed:
            return -self.steering_max_turn_speed

        return turn_speed
