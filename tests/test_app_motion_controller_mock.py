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

import app  # noqa: E402


def run_action(action):
    """
    app.publish_cmd 代表发布到 /cmd_vel_raw 的标准 ROS cmd_vel 语义。
    """

    commands = []

    def fake_publish_cmd(linear_x, angular_z):
        commands.append(
            (
                linear_x,
                angular_z
            )
        )

    original_publish_cmd = app.publish_cmd
    original_duration = app.MOVE_DURATION
    original_last_action = app.last_action

    try:
        app.publish_cmd = fake_publish_cmd
        app.MOVE_DURATION = 0.12
        app.last_action = "stop"

        app.do_move(
            action
        )

        return commands, app.last_action

    finally:
        app.publish_cmd = original_publish_cmd
        app.MOVE_DURATION = original_duration
        app.last_action = original_last_action


def assert_action(action, expected_motion_command, expected_last_action):
    commands, last_action = run_action(
        action
    )

    assert expected_motion_command in commands, (
        action,
        commands,
        expected_motion_command
    )
    assert commands[-1] == (0.0, 0.0), commands
    assert last_action == expected_last_action, (
        action,
        last_action,
        expected_last_action
    )

    print("{} ok -> {}".format(action, commands))


def main():
    assert_action(
        "forward",
        (0.12, 0.0),
        "forward"
    )
    assert_action(
        "backward",
        (-0.12, 0.0),
        "backward"
    )
    assert_action(
        "rotate_left",
        (0.0, 0.03),
        "rotate_left"
    )
    assert_action(
        "rotate_right",
        (0.0, -0.03),
        "rotate_right"
    )
    assert_action(
        "stop",
        (0.0, 0.0),
        "stop"
    )

    print("app MotionController mock tests passed")


if __name__ == "__main__":
    main()
