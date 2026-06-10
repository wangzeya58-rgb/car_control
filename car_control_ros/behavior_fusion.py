#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from car_api_ros import stop, rotate_search, rotate_left, rotate_right, forward
from config import CENTER_DEAD_ZONE, CENTER_RELEASE_ZONE, FOLLOW_DISTANCE, FOLLOW_SPEED, FOLLOW_RELEASE_DISTANCE, SEARCH_DELAY_COUNT

# 状态定义
STATE_SEARCH = "SEARCH"
STATE_FOLLOW_LEFT = "FOLLOW_LEFT"
STATE_FOLLOW_RIGHT = "FOLLOW_RIGHT"
STATE_FOLLOW_FORWARD = "FOLLOW_FORWARD"
STATE_STOP_CENTER = "STOP_CENTER"
STATE_STOP_LIDAR = "STOP_LIDAR"
STATE_STOP_PERSON = "STOP_PERSON"
STATE_LOST_HOLD = "LOST_HOLD"

last_state = STATE_SEARCH# 保存上一帧行为状态；用于状态保持，减少边界抖动
lost_target_count = 0 # 目标丢失计数器，防止瞬间丢失导致频繁切换回搜索状态

def fusion_behavior(
    pub,
    confirmed_person,
    front_distance,
    safe_distance,
    target_offset
):
    """
    有线融合决策逻辑。

    优先级：
    1. 雷达距离过近：强制停车
    2. 没有检测到人：原地搜索
    3. 人偏左：左转
    4. 人偏右：右转
    5. 人在中间且距离较远：前进
    6. 人在中间且距离较近：停车
    """
    # 聲明全局变量，允许修改 last_state   
    global last_state

    global lost_target_count # 目标丢失计数器，防止瞬间丢失导致频繁切换回搜索状态

    # 结果封装函数，方便调试和日志记录
    def make_result(state, stopped):
        return {
            "control_state": state,
            "car_stopped": stopped,
            "front_distance": front_distance,
            "target_offset": target_offset
        }
    
    # 1. 雷达距离过近：强制停车
    if front_distance is not None and front_distance < safe_distance:
        stop(pub)
        last_state = STATE_STOP_LIDAR
        return make_result(STATE_STOP_LIDAR, True)

    # 2. 没有检测到人：原地搜索
    if not confirmed_person:

        lost_target_count += 1

        # 刚丢失目标：保持上一状态，不立刻搜索
        if lost_target_count < SEARCH_DELAY_COUNT:

            if last_state == STATE_FOLLOW_LEFT:
                rotate_left(pub)
                return make_result(STATE_LOST_HOLD, False) 

            if last_state == STATE_FOLLOW_RIGHT:
                rotate_right(pub)
                return make_result(STATE_LOST_HOLD, False)

            if last_state == STATE_FOLLOW_FORWARD:
                forward(pub, FOLLOW_SPEED)
                return make_result(STATE_LOST_HOLD, False)
            
            if last_state == STATE_STOP_CENTER:
                stop(pub)
                return make_result(STATE_STOP_CENTER, True)

        # 连续丢失足够多帧： 才真正进入 SEARCH

        # 根据上一状态决定搜索方向
        if last_state == STATE_FOLLOW_LEFT:
            rotate_left(pub)

        elif last_state == STATE_FOLLOW_RIGHT:
            rotate_right(pub)

        else:
            rotate_search(pub)

        last_state = STATE_SEARCH

        return make_result(STATE_SEARCH, False)

    # 3. 检测到人，但没有有效偏移量：保护性停车
    lost_target_count = 0 # 已經确认有人，重置目标丢失计数器
    if target_offset is None:
        stop(pub)
        return make_result(STATE_STOP_PERSON, True)

    # 4. 人明显在画面左侧：进入左转跟随
    if target_offset < -CENTER_DEAD_ZONE:
        rotate_left(pub)
        last_state = STATE_FOLLOW_LEFT
        return make_result(STATE_FOLLOW_LEFT, False)

    # 5. 人明显在画面右侧：进入右转跟随
    if target_offset > CENTER_DEAD_ZONE:
        rotate_right(pub)
        last_state = STATE_FOLLOW_RIGHT
        return make_result(STATE_FOLLOW_RIGHT, False)

    # 6. 状态保持：如果上一帧正在左转，并且目标还没有完全回到中心释放区，则继续左转
    if last_state == STATE_FOLLOW_LEFT and target_offset < -CENTER_RELEASE_ZONE:
        rotate_left(pub)
        return make_result(STATE_FOLLOW_LEFT, False)

    # 7. 状态保持：如果上一帧正在右转，并且目标还没有完全回到中心释放区，则继续右转
    if last_state == STATE_FOLLOW_RIGHT and target_offset > CENTER_RELEASE_ZONE:
        rotate_right(pub)
        return make_result(STATE_FOLLOW_RIGHT, False)

    # 8. 人在中间区域，并且雷达距离仍然较远：低速前进
    if front_distance is not None and front_distance > FOLLOW_DISTANCE:
        forward(pub, FOLLOW_SPEED)
        last_state = STATE_FOLLOW_FORWARD
        return make_result(STATE_FOLLOW_FORWARD, False)
    ### 状态保持：如果上一帧已经在前进， 并且距离还没有小于释放距离，则继续前进
    if (
        last_state == STATE_FOLLOW_FORWARD
        and front_distance is not None
        and front_distance > FOLLOW_RELEASE_DISTANCE
    ):
        forward(pub, FOLLOW_SPEED)
        return make_result(STATE_FOLLOW_FORWARD, False)

    # 9. 人在中间区域，并且距离较近：停车
    stop(pub)
    last_state = STATE_STOP_CENTER
    lost_target_count = 0 # 目标丢失计数器，防止瞬间丢失导致频繁切换回搜索状态
    return make_result(STATE_STOP_CENTER, True)