#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from car_api_http import (
    stop,
    forward,
    rotate_left,
    rotate_right,
    rotate_search
)

from config_http import (
    CENTER_DEAD_ZONE,
    CENTER_RELEASE_ZONE,
    SEARCH_DELAY_COUNT
)


STATE_SEARCH = "SEARCH"

STATE_FOLLOW_LEFT = "FOLLOW_LEFT"

STATE_FOLLOW_RIGHT = "FOLLOW_RIGHT"

STATE_FOLLOW_FORWARD = "FOLLOW_FORWARD"

STATE_STOP_CENTER = "STOP_CENTER"

STATE_LOST_HOLD = "LOST_HOLD"


# 上一帧状态
last_state = STATE_SEARCH

# 连续丢失目标计数
lost_target_count = 0


def behavior_control(
    confirmed_target,
    target_offset
):

    global last_state
    global lost_target_count

    def make_result(state):

        return {
            "control_state": state,
            "target_offset": target_offset
        }

    # 没有检测到人
    if not confirmed_target:

        lost_target_count += 1

        # 丢失保持阶段
        if lost_target_count < SEARCH_DELAY_COUNT:

            if last_state == STATE_FOLLOW_LEFT:

                rotate_left()

                return make_result(
                    STATE_LOST_HOLD
                )

            if last_state == STATE_FOLLOW_RIGHT:

                rotate_right()

                return make_result(
                    STATE_LOST_HOLD
                )

            if last_state == STATE_FOLLOW_FORWARD:

                forward()

                return make_result(
                    STATE_LOST_HOLD
                )

            if last_state == STATE_STOP_CENTER:

                stop()

                return make_result(
                    STATE_LOST_HOLD
                )

        # 正式 SEARCH
        if last_state == STATE_FOLLOW_LEFT:

            rotate_left()

        elif last_state == STATE_FOLLOW_RIGHT:

            rotate_right()

        else:

            rotate_search()

        last_state = STATE_SEARCH

        return make_result(
            STATE_SEARCH
        )

    # 已重新检测到人
    lost_target_count = 0

    # 无有效 offset
    if target_offset is None:

        stop()

        return make_result(
            STATE_STOP_CENTER
        )

    # 左侧跟随
    if target_offset < -CENTER_DEAD_ZONE:

        rotate_left()

        last_state = STATE_FOLLOW_LEFT

        return make_result(
            STATE_FOLLOW_LEFT
        )

    # 右侧跟随
    if target_offset > CENTER_DEAD_ZONE:

        rotate_right()

        last_state = STATE_FOLLOW_RIGHT

        return make_result(
            STATE_FOLLOW_RIGHT
        )

    # 左侧状态保持
    if (
        last_state == STATE_FOLLOW_LEFT
        and target_offset < -CENTER_RELEASE_ZONE
    ):

        rotate_left()

        return make_result(
            STATE_FOLLOW_LEFT
        )

    # 右侧状态保持
    if (
        last_state == STATE_FOLLOW_RIGHT
        and target_offset > CENTER_RELEASE_ZONE
    ):

        rotate_right()

        return make_result(
            STATE_FOLLOW_RIGHT
        )

    # 中间前进
    forward()

    last_state = STATE_FOLLOW_FORWARD

    return make_result(
        STATE_FOLLOW_FORWARD
    )