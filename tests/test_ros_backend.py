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

from backend.ros_backend import RosBackend  # noqa: E402


def main():
    backend = RosBackend()

    print("=== publish_cmd without publisher ===")
    backend.publish_cmd(
        0.01,
        -0.3
    )

    print("\n=== stop without publisher ===")
    backend.stop()


if __name__ == "__main__":
    main()
