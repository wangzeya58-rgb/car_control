#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import types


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

AGENT_DIR = os.path.join(
    PROJECT_ROOT,
    "car_control_agent"
)

if AGENT_DIR not in sys.path:
    sys.path.insert(
        0,
        AGENT_DIR
    )


class _UnusedBackend:
    def __init__(self, *args, **kwargs):
        raise RuntimeError("mock test must not instantiate real backend")


def install_backend_import_stubs():
    """
    避免 RobotSkillAPI import 时加载真实 ROS / HTTP backend。
    """

    backend_http = types.ModuleType("backend_http")
    backend_http.HttpBackend = _UnusedBackend

    backend_ros = types.ModuleType("backend_ros")
    backend_ros.RosBackend = _UnusedBackend

    sys.modules["backend_http"] = backend_http
    sys.modules["backend_ros"] = backend_ros


install_backend_import_stubs()

from car_control_agent.robot_skill_api import RobotSkillAPI  # noqa: E402
from motion.motion_controller import MotionController  # noqa: E402


class MockBackend:
    def __init__(self):
        self.commands = []
        self.stop_count = 0

    def publish_cmd(self, linear_x, angular_z):
        self.commands.append(
            {
                "linear_x": linear_x,
                "angular_z": angular_z
            }
        )
        return {
            "success": True,
            "action": "publish_cmd",
            "linear_x": linear_x,
            "angular_z": angular_z
        }

    def stop(self):
        self.stop_count += 1
        return {
            "success": True,
            "action": "stop"
        }


def build_skill_api():
    backend = MockBackend()
    skill_api = RobotSkillAPI(
        backend="mock"
    )
    skill_api.motion_backend = backend
    skill_api.motion_controller = MotionController(
        backend_type="mock",
        backend=backend,
        default_forward_speed=0.11,
        default_backward_speed=0.12,
        default_turn_speed=0.13,
        default_search_turn_speed=0.14
    )
    return skill_api, backend


def assert_command(actual, linear_x, angular_z):
    assert actual == {
        "linear_x": linear_x,
        "angular_z": angular_z
    }, actual


def assert_has_command(commands, linear_x, angular_z):
    expected = {
        "linear_x": linear_x,
        "angular_z": angular_z
    }
    assert expected in commands, (
        commands,
        expected
    )


def test_stop_robot():
    skill_api, backend = build_skill_api()

    result = skill_api.stop_robot()

    assert result["success"] is True
    assert backend.commands == []
    assert backend.stop_count == 1


def test_move_forward_short():
    skill_api, backend = build_skill_api()

    result = skill_api.move_forward_short(
        duration=0.12
    )

    assert result["success"] is True
    assert len(backend.commands) >= 1
    assert_has_command(
        backend.commands,
        0.11,
        0.0
    )
    assert backend.stop_count == 1


def test_move_backward_short():
    skill_api, backend = build_skill_api()

    result = skill_api.move_backward_short(
        duration=0.12
    )

    assert result["success"] is True
    assert len(backend.commands) >= 1
    assert_has_command(
        backend.commands,
        -0.12,
        0.0
    )
    assert backend.stop_count == 1


def test_turn_left_short():
    skill_api, backend = build_skill_api()

    result = skill_api.turn_left_short(
        duration=0.12
    )

    assert result["success"] is True
    assert len(backend.commands) >= 1
    assert_has_command(
        backend.commands,
        0.0,
        0.13
    )
    assert backend.stop_count == 1


def test_turn_right_short():
    skill_api, backend = build_skill_api()

    result = skill_api.turn_right_short(
        duration=0.12
    )

    assert result["success"] is True
    assert len(backend.commands) >= 1
    assert_has_command(
        backend.commands,
        0.0,
        -0.13
    )
    assert backend.stop_count == 1


def test_search_target():
    skill_api, backend = build_skill_api()

    result = skill_api.search_target(
        target_class="person"
    )

    assert result["success"] is True
    assert len(backend.commands) >= 1
    assert_has_command(
        backend.commands,
        0.0,
        -0.14
    )
    assert backend.stop_count == 1


def main():
    tests = [
        test_stop_robot,
        test_move_forward_short,
        test_move_backward_short,
        test_turn_left_short,
        test_turn_right_short,
        test_search_target
    ]

    for test in tests:
        test()
        print("{} ok".format(test.__name__))

    print("robot skill motion mock tests passed")


if __name__ == "__main__":
    main()
