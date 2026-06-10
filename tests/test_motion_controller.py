#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys


PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(
        0,
        PROJECT_ROOT
    )

from motion.motion_controller import MotionController  # noqa: E402


class FakeBackend:
    def __init__(self):
        self.commands = []
        self.stop_count = 0

    def publish_cmd(self, linear_x, angular_z):
        self.commands.append(
            (
                linear_x,
                angular_z
            )
        )
        print(
            "FakeBackend.publish_cmd: linear_x={}, angular_z={}".format(
                linear_x,
                angular_z
            )
        )
        return True

    def stop(self):
        self.stop_count += 1
        print("FakeBackend.stop")
        return True


def test_compute_steering(controller):
    print("=== compute_steering ===")

    test_cases = [
        (0.0, 0.0),
        (0.5, 0.0),
        (-0.5, 0.0),
        (0.0, 0.5),
        (10.0, 10.0),
    ]

    for offset, curve_score in test_cases:
        turn_speed = controller.compute_steering(
            offset,
            curve_score
        )
        print(
            "offset={:.3f}, curve_score={:.3f}, turn_speed={:.6f}".format(
                offset,
                curve_score,
                turn_speed
            )
        )


def test_smooth_steering(controller):
    print("\n=== smooth_steering ===")

    for index in range(5):
        smoothed = controller.smooth_steering(
            0.045
        )
        print(
            "step={}, target=0.045000, smoothed={:.6f}".format(
                index + 1,
                smoothed
            )
        )


def test_reset_steering_smoothing(controller):
    print("\n=== reset_steering_smoothing ===")

    controller.reset_steering_smoothing()
    smoothed = controller.smooth_steering(
        0.045
    )
    print(
        "after_reset target=0.045000, smoothed={:.6f}".format(
            smoothed
        )
    )


def test_publish_and_stop(controller):
    print("\n=== publish_cmd ===")
    controller.publish_cmd(
        0.01,
        -0.3
    )

    print("\n=== stop ===")
    controller.stop()


def test_move_forward():
    print("\n=== move_forward ===")

    backend = FakeBackend()
    controller = MotionController(
        backend=backend,
        default_forward_speed=0.12
    )

    controller.move_forward(
        duration=0,
        speed=None
    )

    assert backend.commands == [
        (
            0.0,
            -0.12
        )
    ]
    assert backend.stop_count == 1

    print("move_forward dry-run ok")


def test_without_backend():
    print("\n=== without backend ===")
    controller_without_backend = MotionController()
    controller_without_backend.publish_cmd(
        0.01,
        -0.3
    )
    controller_without_backend.stop()


def main():
    controller = MotionController(
        backend=FakeBackend()
    )

    test_compute_steering(
        controller
    )
    test_smooth_steering(
        controller
    )
    test_reset_steering_smoothing(
        controller
    )
    test_publish_and_stop(
        controller
    )
    test_move_forward()
    test_without_backend()


if __name__ == "__main__":
    main()
