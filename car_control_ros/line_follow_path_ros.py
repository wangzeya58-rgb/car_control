#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import atexit
import time

import cv2
import numpy as np
import rospy
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from sensor_msgs.msg import CompressedImage, Image

from backend.ros_backend import RosBackend
from motion.motion_controller import MotionController


# ROS 图像输入
IMAGE_TOPIC = "/usb_cam/image_raw"
COMPRESSED_IMAGE_TOPIC = "/usb_cam/image_raw/compressed"
CMD_VEL_TOPIC = "/cmd_vel"

# 控制开关和速度参数
ENABLE_CONTROL = True
FORWARD_SPEED = 1.6
TURN_SPEED = 0.025
CURVE_FORWARD_SPEED = 0.50
CURVE_TURN_SPEED = 0.035
SEARCH_TURN_SPEED = 0.015
ACTION_HOLD_TIME = 0.15
PRINT_INTERVAL = 1.0
STEER_DEBUG_INTERVAL = 0.5

# ROI 参数
ROI_Y_START_RATIO = 0.70
ROI_Y_END_RATIO = 0.98
ROI_X_START_RATIO = 0.05
ROI_X_END_RATIO = 0.95

# 图像识别参数
BLACK_THRESHOLD = 120
MORPH_CLOSE_KERNEL_SIZE = 5
MIN_POINT_PIXELS = 20
POINT_BAND_COUNT = 10
POINT_BAND_HEIGHT = 0
MAX_POINT_X_JUMP = 0.28
MIN_CONTINUOUS_POINTS = 3

# 路径判断参数
OFFSET_DEADZONE = 0.20
STRAIGHT_CURVE_SCORE = 0.22
SOFT_CURVE_SCORE = 0.50
HARD_CURVE_FORWARD_RATIO = 0.75
HARD_CURVE_TURN_RATIO = 1.2
CURVE_ENTRY_NEAR_OFFSET = 0.18
HARD_CURVE_NEAR_OFFSET = 0.28
CURVE_PREVIEW_ONLY_SPEED = 0.35
CURVE_PREVIEW_TURN_SPEED = 0.020
INNER_CUT_OFFSET = 0.45
INNER_CUT_TURN_SCALE = 0.75
INNER_CUT_FORWARD_SCALE = 0.90
ENABLE_LOST_RECOVERY = True
LOST_RECOVERY_MAX_TIME = 0.45
LOST_RECOVERY_FORWARD_SPEED = 0.25
LOST_RECOVERY_TURN_SPEED = 0.020
ENABLE_CURVE_MOTION_HOLD = True
CURVE_MOTION_HOLD_TIME = 0.50
CURVE_HOLD_EXIT_LOST_TIME = 0.35
CURVE_MIN_TURN_SPEED = 0.018
CURVE_MAX_TURN_SPEED = 0.055
CURVE_NEAR_OFFSET_FULL_TURN = 0.55
ENABLE_CURVE_TURN_DELAY = True
CURVE_TURN_DELAY_TIME = 0.50
CURVE_DELAY_FORWARD_SPEED = 0.30
CURVE_DELAY_TURN_SPEED = 0.000
CURVE_DELAY_TRIGGER_SCORE = 0.25
CURVE_DELAY_NEAR_OFFSET_LIMIT = 0.22
ENABLE_STARTUP_SLOW_MODE = True
STARTUP_SLOW_TIME = 1.2
STARTUP_FORWARD_SPEED_LIMIT = 0.45
STARTUP_TURN_SPEED_LIMIT = 0.018
ENABLE_PASS_CURVE_MODE = True
PASS_CURVE_MIN_TIME = 0.70
PASS_CURVE_MAX_TIME = 1.00
PASS_CURVE_FORWARD_SPEED = 0.28
PASS_CURVE_TURN_SPEED = 0.000
PASS_CURVE_ENTER_SCORE = 0.28
PASS_CURVE_EXIT_SCORE = 0.12
PASS_CURVE_EXIT_NEAR_OFFSET = 0.25
PASS_CURVE_EXIT_REQUIRED_FRAMES = 4
PASS_CURVE_REENTER_COOLDOWN = 0.60
PASS_CURVE_STEERING_BOOST = 1.20
PASS_CURVE_MAX_TURN_SPEED = 0.040
PASS_CURVE_FORWARD_SCALE = 0.90
PASS_CURVE_MIN_FORWARD_SPEED = 0.26
ENABLE_POST_CURVE_RECENTER = True
POST_CURVE_RECENTER_MIN_TIME = 0.50
POST_CURVE_RECENTER_MAX_TIME = 1.20
POST_CURVE_RECENTER_SPEED = 0.28
POST_CURVE_RECENTER_TURN_SPEED = 0.020
POST_CURVE_RECENTER_EXIT_OFFSET = 0.14
POST_CURVE_RECENTER_EXIT_MID_OFFSET = 0.22
POST_CURVE_RECENTER_EXIT_CURVE_SCORE = 0.18
POST_CURVE_RECENTER_REQUIRED_FRAMES = 5
POST_CURVE_RECENTER_STEERING_BOOST = 1.10
POST_CURVE_RECENTER_MIN_STEERING_BOOST = 0.75
POST_CURVE_RECENTER_MAX_TURN_SPEED = 0.040
POST_CURVE_RECENTER_FORWARD_SCALE = 1.05
POST_CURVE_RECENTER_MIN_FORWARD_SPEED = 0.32
POST_CURVE_RECENTER_TURN_SMOOTHING_ALPHA = 0.45
POST_CURVE_RECENTER_STRAIGHT_FAST_EXIT = True
POST_CURVE_RECENTER_STRAIGHT_EXIT_NEAR_OFFSET = 0.25
POST_CURVE_RECENTER_STRAIGHT_EXIT_MID_OFFSET = 0.30
POST_CURVE_RECENTER_STRAIGHT_EXIT_CURVE_SCORE = 0.12
POST_CURVE_RECENTER_STRAIGHT_EXIT_FRAMES = 3
POST_CURVE_RECENTER_STRAIGHT_MAX_TIME = 0.8
POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_OFFSET = 0.28
POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_MID_OFFSET = 0.28
POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_FAR_OFFSET = 0.35
POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_CURVE_SCORE = 0.18
POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_MIN_POINTS = 8
POST_CURVE_RECENTER_STRAIGHT_HOLD_LOG_INTERVAL = 0.5
POST_CURVE_RECENTER_CMD_LOG_INTERVAL = 0.2
ENABLE_CONTINUOUS_STEERING = True
STEERING_NEAR_GAIN = 0.022
STEERING_CURVE_GAIN = 0.018
STEERING_MAX_TURN_SPEED = 0.045
STEERING_MIN_FORWARD_SPEED = 0.36
STEERING_BASE_FORWARD_SPEED = 0.58
STEERING_CURVE_SLOWDOWN_GAIN = 0.35
STEERING_CURVE_SLOWDOWN_DEADZONE = 0.18
STEERING_DEADZONE = 0.06
STEERING_SMOOTHING_ALPHA = 0.55
ENABLE_STEERING_RATE_LIMIT = False
STEERING_MAX_DELTA_PER_FRAME = 0.010
ENABLE_START_ALIGN_MODE = True
START_ALIGN_WINDOW_TIME = 3.0
START_ALIGN_WINDOW_FRAMES = 120
START_ALIGN_ENTER_OFFSET = 0.28
START_ALIGN_EXIT_OFFSET = 0.14
START_ALIGN_MAX_TIME = 2.0
START_ALIGN_REQUIRED_FRAMES = 4
START_ALIGN_FORWARD_SPEED = 0.18
START_ALIGN_TURN_SPEED = 0.015
START_ALIGN_LARGE_OFFSET = 0.55
ENABLE_PATH_JUMP_GATE = True
MAX_NEAR_OFFSET_JUMP = 0.80
ENABLE_PATH_JUMP_LOST_LATCH = True
PATH_JUMP_LOST_LATCH_MIN_TIME = 0.8
PATH_JUMP_LOST_LATCH_STABLE_FRAMES = 5
PATH_JUMP_LOST_RELEASE_NEAR_OFFSET = 0.35
PATH_JUMP_LOST_RELEASE_MID_OFFSET = 0.35
PATH_JUMP_LOST_RELEASE_MIN_POINTS = 8
PATH_JUMP_LOST_LOG_INTERVAL = 0.5
ENABLE_STRAIGHT_EDGE_GUARD = True
STRAIGHT_EDGE_GUARD_OFFSET = 0.55
STRAIGHT_EDGE_GUARD_RELEASE_OFFSET = 0.38
STRAIGHT_EDGE_GUARD_FORWARD_SPEED = 0.25
STRAIGHT_EDGE_GUARD_TURN_SPEED = 0.030
ENABLE_STRAIGHT_BIAS_GUARD = True
STRAIGHT_BIAS_ENTER_OFFSET = 0.30
STRAIGHT_BIAS_EXIT_OFFSET = 0.20
STRAIGHT_BIAS_MID_EXIT_OFFSET = 0.22
STRAIGHT_BIAS_REQUIRED_FRAMES = 4
STRAIGHT_BIAS_FORWARD_SPEED = 0.28
STRAIGHT_BIAS_TURN_SPEED = 0.012
ENABLE_PRE_CURVE_TRANSITION_GUARD = True
PRE_CURVE_TRANSITION_SCORE_RATIO = 0.85
PRE_CURVE_TRANSITION_MIN_FAR_OFFSET = 0.45
PRE_CURVE_TRANSITION_MIN_MID_OFFSET = 0.30
PRE_CURVE_TRANSITION_MIN_POINTS = 8
PRE_CURVE_TRANSITION_LOG_INTERVAL = 0.5
ENABLE_STRAIGHT_FORWARD_LOCK = True
STRAIGHT_FORWARD_LOCK_NEAR_OFFSET = 0.06
STRAIGHT_FORWARD_LOCK_MID_OFFSET = 0.08
STRAIGHT_FORWARD_LOCK_FAR_OFFSET = 0.10
STRAIGHT_FORWARD_LOCK_CURVE_SCORE = 0.03
STRAIGHT_FORWARD_LOCK_REQUIRED_FRAMES = 3
STRAIGHT_FORWARD_LOCK_WEAK_TURN_DEADZONE = 0.02
STRAIGHT_FORWARD_LOCK_WEAK_TURN_GAIN = 0.04
STRAIGHT_FORWARD_LOCK_WEAK_TURN_MAX = 0.0025
STRAIGHT_FORWARD_LOCK_FORWARD_SPEED = 0.58
FORWARD_LOCK_LOG_INTERVAL = 0.50

# 安全停车参数
STOP_REPEAT_COUNT = 20
STOP_REPEAT_INTERVAL = 0.05
PUBLISHER_CONNECT_WAIT = 0.5

# 显示参数
DISPLAY_EVERY_N_FRAMES = 2
WINDOW_DEBUG = "Line Follow Debug"

# road_state
ROAD_LOST = "LOST"
ROAD_STRAIGHT = "STRAIGHT"
ROAD_SOFT_CURVE_LEFT = "SOFT_CURVE_LEFT"
ROAD_SOFT_CURVE_RIGHT = "SOFT_CURVE_RIGHT"
ROAD_HARD_CURVE_LEFT = "HARD_CURVE_LEFT"
ROAD_HARD_CURVE_RIGHT = "HARD_CURVE_RIGHT"


bridge = CvBridge()
motion_controller = MotionController(
    backend_type="ros",
    steering_near_gain=STEERING_NEAR_GAIN,
    steering_curve_gain=STEERING_CURVE_GAIN,
    steering_max_turn_speed=STEERING_MAX_TURN_SPEED,
    steering_smoothing_alpha=STEERING_SMOOTHING_ALPHA
)
ros_backend = RosBackend()
motion_controller.set_backend(
    ros_backend
)
latest_frame = None
last_frame_time = None
cmd_pub_global = None
emergency_stop_done = False
curve_hold_action = None
curve_hold_direction = None
curve_hold_start_time = 0.0
curve_hold_last_seen_time = 0.0
curve_delay_active = False
curve_delay_direction = None
curve_delay_start_time = 0.0
current_near_offset = None
current_analysis = None
program_start_time = None
pass_curve_active = False
pass_curve_direction = None
pass_curve_start_time = 0.0
pass_curve_exit_count = 0
post_curve_recenter_active = False
post_curve_recenter_start_time = 0.0
post_curve_recenter_exit_count = 0
post_curve_recenter_direction = None
last_post_curve_recenter_end_time = 0.0
post_curve_recenter_straight_exit_count = 0
last_recenter_cmd_log_time = 0.0
last_recenter_straight_hold_log_time = 0.0
previous_post_curve_recenter_turn_speed = 0.0
has_previous_post_curve_recenter_turn_speed = False
previous_rate_limited_turn_speed = 0.0
start_align_active = False
start_align_start_time = 0.0
start_align_stable_count = 0
start_align_frame_count = 0
start_align_done = False
last_steer_debug_print_time = 0.0
last_forward_lock_log_time = 0.0
straight_forward_lock_stable_count = 0
last_trusted_near_offset = None
path_jump_lost_latch = False
path_jump_lost_latch_start_time = 0.0
path_jump_lost_latch_stable_count = 0
last_path_jump_lost_log_time = 0.0
last_debug_action = None
straight_edge_guard_active = False
straight_bias_guard_active = False
straight_bias_guard_stable_count = 0
straight_bias_guard_direction = None
last_pre_curve_transition_log_time = 0.0


def publish_cmd(cmd_pub, linear_x, angular_z):
    """
    保持当前项目已验证的小车方向映射。

    linear.x:
        正值右转，负值左转。

    angular.z:
        负值前进，正值后退。

    这个函数保留旧调用签名，兼容现有所有调用点。
    A/B 回退验证阶段，正常运动保持原始 ROS Twist 直接发布。
    """

    linear_x, angular_z = apply_startup_slow_mode(
        linear_x,
        angular_z
    )

    msg = Twist()
    msg.linear.x = linear_x
    msg.angular.z = angular_z
    cmd_pub.publish(msg)


def clamp_abs(value, limit):
    if value > limit:
        return limit

    if value < -limit:
        return -limit

    return value


def clamp(value, min_value, max_value):
    if value < min_value:
        return min_value

    if value > max_value:
        return max_value

    return value


def reset_steering_rate_limit():
    global previous_rate_limited_turn_speed

    previous_rate_limited_turn_speed = 0.0


def apply_steering_rate_limit(target_turn_speed):
    global previous_rate_limited_turn_speed

    if not ENABLE_STEERING_RATE_LIMIT:
        previous_rate_limited_turn_speed = target_turn_speed
        return target_turn_speed

    delta = target_turn_speed - previous_rate_limited_turn_speed

    if delta > STEERING_MAX_DELTA_PER_FRAME:
        target_turn_speed = (
            previous_rate_limited_turn_speed
            + STEERING_MAX_DELTA_PER_FRAME
        )

    if delta < -STEERING_MAX_DELTA_PER_FRAME:
        target_turn_speed = (
            previous_rate_limited_turn_speed
            - STEERING_MAX_DELTA_PER_FRAME
        )

    previous_rate_limited_turn_speed = target_turn_speed

    return target_turn_speed


def apply_startup_slow_mode(linear_x, angular_z):
    if not ENABLE_STARTUP_SLOW_MODE:
        return linear_x, angular_z

    if program_start_time is None:
        return linear_x, angular_z

    now_sec = rospy.Time.now().to_sec()

    if now_sec - program_start_time > STARTUP_SLOW_TIME:
        return linear_x, angular_z

    return (
        clamp_abs(
            linear_x,
            STARTUP_TURN_SPEED_LIMIT
        ),
        clamp_abs(
            angular_z,
            STARTUP_FORWARD_SPEED_LIMIT
        )
    )


def publish_single_stop(cmd_pub):
    ros_backend.stop()


def emergency_stop(cmd_pub, silent=False):
    """
    连续发布 stop，处理退出或异常时的残留速度。
    """

    global emergency_stop_done

    motion_controller.reset_steering_smoothing()

    if cmd_pub is None:
        return

    if emergency_stop_done:
        return

    emergency_stop_done = True

    if not silent:
        print("执行紧急停车")

    for _ in range(STOP_REPEAT_COUNT):
        publish_single_stop(cmd_pub)
        time.sleep(STOP_REPEAT_INTERVAL)


def atexit_stop():
    if cmd_pub_global is not None:
        emergency_stop(
            cmd_pub_global,
            silent=True
        )


def image_callback(msg):
    global latest_frame
    global last_frame_time

    try:
        latest_frame = bridge.imgmsg_to_cv2(
            msg,
            desired_encoding="bgr8"
        )
        last_frame_time = rospy.Time.now()

    except Exception as e:
        rospy.logwarn("图像转换失败: %s", e)


def compressed_image_callback(msg):
    global latest_frame
    global last_frame_time

    try:
        np_arr = np.frombuffer(
            msg.data,
            np.uint8
        )
        latest_frame = cv2.imdecode(
            np_arr,
            cv2.IMREAD_COLOR
        )
        last_frame_time = rospy.Time.now()

    except Exception as e:
        rospy.logwarn("压缩图像转换失败: %s", e)


def crop_roi(frame):
    height, width = frame.shape[:2]

    y1 = int(height * ROI_Y_START_RATIO)
    y2 = int(height * ROI_Y_END_RATIO)
    x1 = int(width * ROI_X_START_RATIO)
    x2 = int(width * ROI_X_END_RATIO)

    y1 = max(0, min(height - 1, y1))
    y2 = max(y1 + 1, min(height, y2))
    x1 = max(0, min(width - 1, x1))
    x2 = max(x1 + 1, min(width, x2))

    return frame[y1:y2, x1:x2], {
        "x1": x1,
        "y1": y1,
        "x2": x2,
        "y2": y2
    }


def make_mask(roi):
    gray = cv2.cvtColor(
        roi,
        cv2.COLOR_BGR2GRAY
    )

    _, mask = cv2.threshold(
        gray,
        BLACK_THRESHOLD,
        255,
        cv2.THRESH_BINARY_INV
    )

    kernel = np.ones(
        (MORPH_CLOSE_KERNEL_SIZE, MORPH_CLOSE_KERNEL_SIZE),
        np.uint8
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel
    )

    return mask


def extract_path_points(mask):
    """
    从 ROI mask 底部到顶部采样多个水平带，提取路径点。

    返回点坐标使用 ROI 局部坐标，顺序为近处到远处。
    """

    roi_height, _ = mask.shape[:2]
    band_height = POINT_BAND_HEIGHT

    if band_height <= 0:
        band_height = max(
            1,
            roi_height // POINT_BAND_COUNT
        )

    path_points = []

    for band_index in range(POINT_BAND_COUNT):
        band_y2 = roi_height - band_index * band_height
        band_y1 = band_y2 - band_height

        if band_y2 <= 0:
            break

        band_y1 = max(
            0,
            band_y1
        )
        band_y2 = min(
            roi_height,
            band_y2
        )

        band = mask[band_y1:band_y2, :]
        ys, xs = np.where(band > 0)

        if len(xs) < MIN_POINT_PIXELS:
            continue

        point_x = int(
            np.median(xs)
        )
        point_y = int(
            (band_y1 + band_y2) / 2
        )

        path_points.append(
            (point_x, point_y)
        )

    return path_points


def filter_continuous_path_points(path_points, roi_width):
    """
    从近处点开始，保留横向变化连续的路径点。
    """

    if not path_points:
        return []

    if roi_width <= 0:
        return []

    filtered_points = [
        path_points[0]
    ]
    previous_point = path_points[0]

    for current_point in path_points[1:]:
        normalized_jump = (
            abs(current_point[0] - previous_point[0]) / float(roi_width)
        )

        if normalized_jump <= MAX_POINT_X_JUMP:
            filtered_points.append(
                current_point
            )
            previous_point = current_point
        else:
            break

    return filtered_points


def calc_offset(point, roi_width):
    if point is None:
        return None

    roi_center_x = roi_width / 2.0

    if roi_center_x <= 0:
        return None

    return (
        point[0] - roi_center_x
    ) / roi_center_x


def average_point(points):
    if not points:
        return None

    xs = [
        point[0]
        for point in points
    ]
    ys = [
        point[1]
        for point in points
    ]

    return (
        int(sum(xs) / len(xs)),
        int(sum(ys) / len(ys))
    )


def analyze_path_points(path_points, roi_width):
    point_count = len(path_points)

    if point_count == 0:
        return {
            "road_state": ROAD_LOST,
            "point_count": point_count,
            "near_offset": None,
            "mid_offset": None,
            "far_offset": None,
            "curve_score": None,
            "heading_score": None
        }

    near_point = average_point(
        path_points[:2]
    )
    mid_start = max(
        0,
        point_count // 3
    )
    mid_end = max(
        mid_start + 1,
        point_count * 2 // 3
    )
    mid_point = average_point(
        path_points[mid_start:mid_end]
    )
    far_point = average_point(
        path_points[-2:]
    )

    near_offset = calc_offset(
        near_point,
        roi_width
    )
    mid_offset = calc_offset(
        mid_point,
        roi_width
    )
    far_offset = calc_offset(
        far_point,
        roi_width
    )

    curve_score = None
    if near_offset is not None and far_offset is not None:
        curve_score = far_offset - near_offset

    heading_score = None
    if near_offset is not None and mid_offset is not None:
        heading_score = mid_offset - near_offset

    road_state = classify_road_state(
        point_count,
        curve_score
    )

    return {
        "road_state": road_state,
        "point_count": point_count,
        "near_offset": near_offset,
        "mid_offset": mid_offset,
        "far_offset": far_offset,
        "curve_score": curve_score,
        "heading_score": heading_score
    }


def classify_road_state(point_count, curve_score):
    if point_count < MIN_CONTINUOUS_POINTS or curve_score is None:
        return ROAD_LOST

    abs_curve = abs(
        curve_score
    )

    if point_count >= 5 and abs_curve < STRAIGHT_CURVE_SCORE:
        return ROAD_STRAIGHT

    if abs_curve < SOFT_CURVE_SCORE:
        if curve_score < 0:
            return ROAD_SOFT_CURVE_LEFT

        return ROAD_SOFT_CURVE_RIGHT

    if curve_score < 0:
        return ROAD_HARD_CURVE_LEFT

    return ROAD_HARD_CURVE_RIGHT


def get_action(analysis):
    road_state = analysis["road_state"]
    near_offset = analysis["near_offset"]
    curve_score = analysis["curve_score"]

    if road_state == ROAD_LOST:
        return "stop_lost"

    if road_state == ROAD_STRAIGHT:
        if near_offset is None:
            return "stop_lost"

        if near_offset < -OFFSET_DEADZONE:
            return "turn_left"

        if near_offset > OFFSET_DEADZONE:
            return "turn_right"

        return "forward"

    if road_state in {
        ROAD_SOFT_CURVE_LEFT,
        ROAD_SOFT_CURVE_RIGHT,
        ROAD_HARD_CURVE_LEFT,
        ROAD_HARD_CURVE_RIGHT
    }:
        return get_curve_action(
            near_offset,
            curve_score
        )

    return "stop_lost"


def get_curve_direction(near_offset, curve_score):
    if curve_score is not None:
        if curve_score < 0:
            return "left"

        if curve_score > 0:
            return "right"

    if near_offset is not None:
        if near_offset < 0:
            return "left"

        if near_offset > 0:
            return "right"

    return None


def get_curve_action(near_offset, curve_score):
    if near_offset is None:
        return "stop_lost"

    direction = get_curve_direction(
        near_offset,
        curve_score
    )

    if direction is None:
        return "stop_lost"

    if abs(near_offset) < CURVE_ENTRY_NEAR_OFFSET:
        if direction == "left":
            return "curve_preview_left"

        return "curve_preview_right"

    if direction == "left" and near_offset < -INNER_CUT_OFFSET:
        return "curve_left_inner_guard"

    if direction == "right" and near_offset > INNER_CUT_OFFSET:
        return "curve_right_inner_guard"

    if abs(near_offset) >= HARD_CURVE_NEAR_OFFSET:
        if direction == "left":
            return "hard_curve_left"

        return "hard_curve_right"

    if direction == "left":
        return "curve_left"

    return "curve_right"


def is_valid_motion_action(action):
    return action in {
        "forward",
        "turn_left",
        "turn_right",
        "pass_curve_left",
        "pass_curve_right",
        "post_curve_recenter_left",
        "post_curve_recenter_right",
        "curve_preview_left",
        "curve_preview_right",
        "curve_hold_left",
        "curve_hold_right",
        "curve_left",
        "curve_right",
        "curve_left_inner_guard",
        "curve_right_inner_guard",
        "hard_curve_left",
        "hard_curve_right",
        "straight_bias_guard_left",
        "straight_bias_guard_right"
    }


def is_pass_curve_action(action):
    return action in {
        "pass_curve_left",
        "pass_curve_right"
    }


def is_post_curve_recenter_action(action):
    return action in {
        "post_curve_recenter_left",
        "post_curve_recenter_right"
    }


def is_start_align_action(action):
    return action in {
        "start_align_left",
        "start_align_right",
        "start_align_turn_left",
        "start_align_turn_right",
        "start_align_stop"
    }


def is_straight_bias_guard_action(action):
    return action in {
        "straight_bias_guard_left",
        "straight_bias_guard_right"
    }


def is_continuous_steering_action(action):
    return action == "continuous_steering"


def is_curve_action(action):
    return action in {
        "curve_preview_left",
        "curve_preview_right",
        "curve_left",
        "curve_right",
        "hard_curve_left",
        "hard_curve_right",
        "curve_left_inner_guard",
        "curve_right_inner_guard"
    }


def get_action_direction(action):
    if "left" in action:
        return "left"

    if "right" in action:
        return "right"

    return None


def compute_curve_turn_speed(near_offset):
    if near_offset is None:
        return CURVE_MIN_TURN_SPEED

    offset_abs = abs(
        near_offset
    )
    ratio = min(
        offset_abs / CURVE_NEAR_OFFSET_FULL_TURN,
        1.0
    )

    return (
        CURVE_MIN_TURN_SPEED
        + ratio * (CURVE_MAX_TURN_SPEED - CURVE_MIN_TURN_SPEED)
    )


def compute_continuous_steering(analysis):
    if not ENABLE_CONTINUOUS_STEERING:
        return None

    near_offset = analysis["near_offset"]
    curve_score = analysis["curve_score"]
    road_state = analysis["road_state"]

    if road_state == ROAD_LOST:
        return None

    if near_offset is None:
        near_offset = 0.0

    if curve_score is None:
        curve_score = 0.0

    if abs(near_offset) < STEERING_DEADZONE:
        near_term = 0.0
    else:
        near_term = near_offset

    steering = motion_controller.compute_steering(
        offset=near_term,
        curve_score=curve_score
    )

    curve_abs = abs(
        curve_score
    )
    if curve_abs < STEERING_CURVE_SLOWDOWN_DEADZONE:
        slowdown_curve = 0.0
    else:
        slowdown_curve = curve_abs - STEERING_CURVE_SLOWDOWN_DEADZONE

    forward_speed = (
        STEERING_BASE_FORWARD_SPEED
        - STEERING_CURVE_SLOWDOWN_GAIN * slowdown_curve
    )
    forward_speed = clamp(
        forward_speed,
        STEERING_MIN_FORWARD_SPEED,
        STEERING_BASE_FORWARD_SPEED
    )

    return {
        "turn_speed": steering,
        "forward_speed": forward_speed
    }


def compute_pass_curve_command():
    command = compute_continuous_steering(
        current_analysis
    )

    if command is None:
        if pass_curve_direction == "left":
            turn_speed = -PASS_CURVE_TURN_SPEED
        elif pass_curve_direction == "right":
            turn_speed = PASS_CURVE_TURN_SPEED
        else:
            turn_speed = 0.0

        return {
            "turn_speed": turn_speed,
            "forward_speed": PASS_CURVE_FORWARD_SPEED
        }

    base_turn_speed = command["turn_speed"]
    base_forward_speed = command["forward_speed"]

    if pass_curve_direction == "left":
        turn_speed = -abs(
            base_turn_speed
        )
    elif pass_curve_direction == "right":
        turn_speed = abs(
            base_turn_speed
        )
    else:
        turn_speed = base_turn_speed

    turn_speed = turn_speed * PASS_CURVE_STEERING_BOOST
    turn_speed = clamp(
        turn_speed,
        -PASS_CURVE_MAX_TURN_SPEED,
        PASS_CURVE_MAX_TURN_SPEED
    )

    forward_speed = max(
        PASS_CURVE_MIN_FORWARD_SPEED,
        base_forward_speed * PASS_CURVE_FORWARD_SCALE
    )

    return {
        "turn_speed": turn_speed,
        "forward_speed": forward_speed
    }


def compute_post_curve_recenter_command(action):
    command = compute_continuous_steering(
        current_analysis
    )

    if command is None:
        if action == "post_curve_recenter_left":
            turn_speed = -POST_CURVE_RECENTER_TURN_SPEED
        elif action == "post_curve_recenter_right":
            turn_speed = POST_CURVE_RECENTER_TURN_SPEED
        else:
            turn_speed = 0.0

        return {
            "turn_speed": turn_speed,
            "forward_speed": POST_CURVE_RECENTER_SPEED
        }

    if action == "post_curve_recenter_left":
        direction = "left"
    elif action == "post_curve_recenter_right":
        direction = "right"
    else:
        direction = None

    base_turn_speed = command["turn_speed"]

    if direction == "left":
        turn_speed = -abs(
            base_turn_speed
        )
    elif direction == "right":
        turn_speed = abs(
            base_turn_speed
        )
    else:
        turn_speed = base_turn_speed

    curve_score = None
    if current_analysis is not None:
        curve_score = current_analysis["curve_score"]

    boost = compute_post_curve_recenter_boost(
        curve_score
    )
    turn_speed = turn_speed * boost
    turn_speed = clamp(
        turn_speed,
        -POST_CURVE_RECENTER_MAX_TURN_SPEED,
        POST_CURVE_RECENTER_MAX_TURN_SPEED
    )

    forward_speed = max(
        POST_CURVE_RECENTER_MIN_FORWARD_SPEED,
        command["forward_speed"] * POST_CURVE_RECENTER_FORWARD_SCALE
    )

    return {
        "turn_speed": turn_speed,
        "forward_speed": forward_speed,
        "boost": boost,
        "curve_score": curve_score
    }


def compute_post_curve_recenter_boost(curve_score):
    if curve_score is None:
        return POST_CURVE_RECENTER_STEERING_BOOST

    abs_curve = abs(
        curve_score
    )
    exit_curve = POST_CURVE_RECENTER_EXIT_CURVE_SCORE

    if abs_curve >= exit_curve * 2.0:
        return POST_CURVE_RECENTER_STEERING_BOOST

    if abs_curve <= exit_curve:
        return POST_CURVE_RECENTER_MIN_STEERING_BOOST

    ratio = (
        abs_curve - exit_curve
    ) / exit_curve

    return (
        POST_CURVE_RECENTER_MIN_STEERING_BOOST
        + ratio * (
            POST_CURVE_RECENTER_STEERING_BOOST
            - POST_CURVE_RECENTER_MIN_STEERING_BOOST
        )
    )


def smooth_post_curve_recenter_turn(turn_speed):
    global previous_post_curve_recenter_turn_speed
    global has_previous_post_curve_recenter_turn_speed

    if not has_previous_post_curve_recenter_turn_speed:
        previous_post_curve_recenter_turn_speed = turn_speed
        has_previous_post_curve_recenter_turn_speed = True
        return turn_speed

    smoothed_turn = (
        POST_CURVE_RECENTER_TURN_SMOOTHING_ALPHA * turn_speed
        + (1.0 - POST_CURVE_RECENTER_TURN_SMOOTHING_ALPHA)
        * previous_post_curve_recenter_turn_speed
    )
    previous_post_curve_recenter_turn_speed = smoothed_turn
    return smoothed_turn


def is_path_jump_suspicious(analysis):
    global last_trusted_near_offset

    if not ENABLE_PATH_JUMP_GATE:
        return False

    near_offset = analysis["near_offset"]

    if near_offset is None:
        return False

    if last_trusted_near_offset is None:
        last_trusted_near_offset = near_offset
        return False

    jump = abs(
        near_offset - last_trusted_near_offset
    )

    if jump > MAX_NEAR_OFFSET_JUMP:
        print(
            "path_jump_gate | last:{:.3f} | current:{:.3f} | jump:{:.3f}".format(
                last_trusted_near_offset,
                near_offset,
                jump
            )
        )
        return True

    last_trusted_near_offset = near_offset
    return False


def reset_curve_recovery_state_for_path_jump():
    global pass_curve_active
    global pass_curve_direction
    global pass_curve_exit_count
    global post_curve_recenter_active
    global post_curve_recenter_exit_count
    global post_curve_recenter_direction
    global post_curve_recenter_straight_exit_count
    global curve_hold_direction
    global curve_hold_action

    pass_curve_active = False
    pass_curve_direction = None
    pass_curve_exit_count = 0
    post_curve_recenter_active = False
    post_curve_recenter_exit_count = 0
    post_curve_recenter_direction = None
    post_curve_recenter_straight_exit_count = 0
    curve_hold_direction = None
    curve_hold_action = None


def start_path_jump_lost_latch(now_sec):
    global path_jump_lost_latch
    global path_jump_lost_latch_start_time
    global path_jump_lost_latch_stable_count
    global last_path_jump_lost_log_time

    if not ENABLE_PATH_JUMP_LOST_LATCH:
        return

    path_jump_lost_latch = True
    path_jump_lost_latch_start_time = now_sec
    path_jump_lost_latch_stable_count = 0
    last_path_jump_lost_log_time = 0.0
    reset_curve_recovery_state_for_path_jump()


def is_path_jump_lost_release_stable(analysis):
    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]

    if near_offset is None or mid_offset is None:
        return False

    if analysis["point_count"] < PATH_JUMP_LOST_RELEASE_MIN_POINTS:
        return False

    return (
        abs(near_offset) <= PATH_JUMP_LOST_RELEASE_NEAR_OFFSET
        and abs(mid_offset) <= PATH_JUMP_LOST_RELEASE_MID_OFFSET
    )


def print_path_jump_lost_hold(analysis, elapsed, now_sec):
    global last_path_jump_lost_log_time

    if now_sec - last_path_jump_lost_log_time < PATH_JUMP_LOST_LOG_INTERVAL:
        return

    print(
        "path_jump_lost_hold | near:{} | mid:{} | far:{} | point_count:{} | stable_count:{} | elapsed:{:.3f}".format(
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            analysis["point_count"],
            path_jump_lost_latch_stable_count,
            elapsed
        )
    )
    last_path_jump_lost_log_time = now_sec


def print_path_jump_lost_release(analysis):
    print(
        "path_jump_lost_release | near:{} | mid:{} | far:{} | point_count:{} | stable_count:{}".format(
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            analysis["point_count"],
            path_jump_lost_latch_stable_count
        )
    )


def apply_path_jump_lost_latch(analysis, now_sec):
    global path_jump_lost_latch
    global path_jump_lost_latch_stable_count
    global last_trusted_near_offset

    if not ENABLE_PATH_JUMP_LOST_LATCH:
        return False

    if not path_jump_lost_latch:
        return False

    elapsed = now_sec - path_jump_lost_latch_start_time

    if (
        elapsed >= PATH_JUMP_LOST_LATCH_MIN_TIME
        and is_path_jump_lost_release_stable(analysis)
    ):
        path_jump_lost_latch_stable_count += 1
    else:
        path_jump_lost_latch_stable_count = 0

    if path_jump_lost_latch_stable_count >= PATH_JUMP_LOST_LATCH_STABLE_FRAMES:
        print_path_jump_lost_release(
            analysis
        )
        last_trusted_near_offset = analysis["near_offset"]
        path_jump_lost_latch = False
        path_jump_lost_latch_stable_count = 0
        return False

    print_path_jump_lost_hold(
        analysis,
        elapsed,
        now_sec
    )
    return True


def get_curve_direction_from_score(curve_score):
    if curve_score < 0:
        return "left"

    if curve_score > 0:
        return "right"

    return None


def is_start_align_window_open(now_sec):
    if program_start_time is None:
        return False

    if now_sec - program_start_time <= START_ALIGN_WINDOW_TIME:
        return True

    if start_align_frame_count <= START_ALIGN_WINDOW_FRAMES:
        return True

    return False


def log_start_align_event(event, reason, analysis, direction, elapsed):
    print(
        "start_align_{} | reason:{} | road:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{} | stable_count:{} | direction:{} | elapsed:{:.3f} | done:{}".format(
            event,
            reason,
            analysis["road_state"],
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            format_value(analysis["curve_score"]),
            analysis["point_count"],
            start_align_stable_count,
            direction,
            elapsed,
            start_align_done
        )
    )


def apply_start_align_mode(action, analysis, now_sec):
    global start_align_active
    global start_align_start_time
    global start_align_stable_count
    global start_align_done

    if not ENABLE_START_ALIGN_MODE:
        return action

    road_state = analysis["road_state"]
    near_offset = analysis["near_offset"]
    point_count = analysis["point_count"]

    if not start_align_active:
        if start_align_done:
            return action

        if not is_start_align_window_open(
            now_sec
        ):
            return action

        if road_state != ROAD_STRAIGHT:
            return action

        if near_offset is None or point_count < 5:
            return action

        if abs(near_offset) <= START_ALIGN_ENTER_OFFSET:
            return action

        start_align_active = True
        start_align_start_time = now_sec
        start_align_stable_count = 0
        direction = get_curve_direction(
            near_offset,
            analysis["curve_score"]
        )
        log_start_align_event(
            "enter",
            "offset_large",
            analysis,
            direction,
            0.0
        )

    if road_state != ROAD_STRAIGHT:
        elapsed = now_sec - start_align_start_time
        direction = get_curve_direction(
            near_offset,
            analysis["curve_score"]
        )
        start_align_active = False
        start_align_stable_count = 0
        start_align_done = True
        log_start_align_event(
            "exit",
            "road_state_changed",
            analysis,
            direction,
            elapsed
        )
        return action

    if now_sec - start_align_start_time > START_ALIGN_MAX_TIME:
        elapsed = now_sec - start_align_start_time
        direction = get_curve_direction(
            near_offset,
            analysis["curve_score"]
        )
        start_align_active = False
        start_align_stable_count = 0
        start_align_done = True
        log_start_align_event(
            "exit",
            "timeout",
            analysis,
            direction,
            elapsed
        )
        return action

    if near_offset is None or point_count < 5:
        return "start_align_stop"

    if abs(near_offset) <= START_ALIGN_EXIT_OFFSET:
        start_align_stable_count += 1
        if start_align_stable_count >= START_ALIGN_REQUIRED_FRAMES:
            elapsed = now_sec - start_align_start_time
            direction = get_curve_direction(
                near_offset,
                analysis["curve_score"]
            )
            start_align_active = False
            start_align_stable_count = 0
            start_align_done = True
            log_start_align_event(
                "exit",
                "offset_stable",
                analysis,
                direction,
                elapsed
            )

        return action
    else:
        start_align_stable_count = 0

    if near_offset > START_ALIGN_LARGE_OFFSET:
        return "start_align_turn_right"

    if near_offset < -START_ALIGN_LARGE_OFFSET:
        return "start_align_turn_left"

    if near_offset > START_ALIGN_EXIT_OFFSET:
        return "start_align_right"

    if near_offset < -START_ALIGN_EXIT_OFFSET:
        return "start_align_left"

    return "start_align_stop"


def should_enter_pass_curve(analysis, now_sec):
    if not ENABLE_PASS_CURVE_MODE:
        return False

    road_state = analysis["road_state"]
    near_offset = analysis["near_offset"]

    if road_state not in {
        ROAD_SOFT_CURVE_LEFT,
        ROAD_SOFT_CURVE_RIGHT,
        ROAD_HARD_CURVE_LEFT,
        ROAD_HARD_CURVE_RIGHT
    }:
        return False

    if near_offset is None:
        return False

    if abs(near_offset) > 0.30:
        return False

    if post_curve_recenter_active:
        return False

    if now_sec - last_post_curve_recenter_end_time < PASS_CURVE_REENTER_COOLDOWN:
        return False

    curve_score = analysis["curve_score"]

    if curve_score is None:
        return False

    return abs(curve_score) >= PASS_CURVE_ENTER_SCORE


def should_exit_pass_curve(analysis):
    global pass_curve_exit_count

    curve_score = analysis["curve_score"]
    near_offset = analysis["near_offset"]

    if curve_score is None or near_offset is None:
        pass_curve_exit_count = 0
        return False

    if (
        abs(curve_score) <= PASS_CURVE_EXIT_SCORE
        and abs(near_offset) <= PASS_CURVE_EXIT_NEAR_OFFSET
    ):
        pass_curve_exit_count += 1
    else:
        pass_curve_exit_count = 0

    return pass_curve_exit_count >= PASS_CURVE_EXIT_REQUIRED_FRAMES


def get_pass_curve_action():
    if pass_curve_direction == "left":
        return "pass_curve_left"

    if pass_curve_direction == "right":
        return "pass_curve_right"

    return "stop_lost"


def start_post_curve_recenter(now_sec, direction=None):
    global post_curve_recenter_active
    global post_curve_recenter_start_time
    global post_curve_recenter_exit_count
    global post_curve_recenter_direction
    global post_curve_recenter_straight_exit_count
    global last_recenter_straight_hold_log_time
    global previous_post_curve_recenter_turn_speed
    global has_previous_post_curve_recenter_turn_speed

    post_curve_recenter_active = True
    post_curve_recenter_start_time = now_sec
    post_curve_recenter_exit_count = 0
    post_curve_recenter_straight_exit_count = 0
    last_recenter_straight_hold_log_time = 0.0
    previous_post_curve_recenter_turn_speed = 0.0
    has_previous_post_curve_recenter_turn_speed = False
    post_curve_recenter_direction = direction


def finish_post_curve_recenter(now_sec):
    global post_curve_recenter_active
    global post_curve_recenter_exit_count
    global post_curve_recenter_direction
    global post_curve_recenter_straight_exit_count
    global last_post_curve_recenter_end_time
    global last_recenter_straight_hold_log_time
    global previous_post_curve_recenter_turn_speed
    global has_previous_post_curve_recenter_turn_speed

    post_curve_recenter_active = False
    post_curve_recenter_exit_count = 0
    post_curve_recenter_direction = None
    post_curve_recenter_straight_exit_count = 0
    last_recenter_straight_hold_log_time = 0.0
    previous_post_curve_recenter_turn_speed = 0.0
    has_previous_post_curve_recenter_turn_speed = False
    last_post_curve_recenter_end_time = now_sec


def get_post_curve_recenter_action(near_offset):
    global post_curve_recenter_direction

    if near_offset > POST_CURVE_RECENTER_EXIT_OFFSET:
        post_curve_recenter_direction = "right"
        return "post_curve_recenter_right"

    if near_offset < -POST_CURVE_RECENTER_EXIT_OFFSET:
        post_curve_recenter_direction = "left"
        return "post_curve_recenter_left"

    if post_curve_recenter_direction == "right":
        return "post_curve_recenter_right"

    if post_curve_recenter_direction == "left":
        return "post_curve_recenter_left"

    if near_offset >= 0:
        post_curve_recenter_direction = "right"
        return "post_curve_recenter_right"

    post_curve_recenter_direction = "left"
    return "post_curve_recenter_left"


def is_post_curve_recenter_straight_fast_stable(analysis):
    if not POST_CURVE_RECENTER_STRAIGHT_FAST_EXIT:
        return False

    if analysis["road_state"] != ROAD_STRAIGHT:
        return False

    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]
    curve_score = analysis["curve_score"]

    if near_offset is None or mid_offset is None or curve_score is None:
        return False

    return (
        abs(near_offset) <= POST_CURVE_RECENTER_STRAIGHT_EXIT_NEAR_OFFSET
        and abs(mid_offset) <= POST_CURVE_RECENTER_STRAIGHT_EXIT_MID_OFFSET
        and abs(curve_score) <= POST_CURVE_RECENTER_STRAIGHT_EXIT_CURVE_SCORE
    )


def should_force_exit_post_curve_recenter_on_straight(analysis, elapsed):
    if not POST_CURVE_RECENTER_STRAIGHT_FAST_EXIT:
        return False

    if analysis["road_state"] != ROAD_STRAIGHT:
        return False

    if elapsed < POST_CURVE_RECENTER_STRAIGHT_MAX_TIME:
        return False

    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]
    far_offset = analysis["far_offset"]
    curve_score = analysis["curve_score"]

    if (
        near_offset is None
        or mid_offset is None
        or far_offset is None
        or curve_score is None
    ):
        return False

    if analysis["point_count"] < POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_MIN_POINTS:
        return False

    return (
        abs(near_offset) <= POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_OFFSET
        and abs(mid_offset) <= POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_MID_OFFSET
        and abs(far_offset) <= POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_FAR_OFFSET
        and abs(curve_score) <= POST_CURVE_RECENTER_STRAIGHT_FORCE_EXIT_CURVE_SCORE
    )


def apply_pass_curve_mode(action, analysis, now_sec):
    global pass_curve_active
    global pass_curve_direction
    global pass_curve_start_time
    global pass_curve_exit_count

    if not ENABLE_PASS_CURVE_MODE:
        return action

    if is_start_align_action(action):
        return action

    if not pass_curve_active and should_enter_pass_curve(analysis, now_sec):
        pass_curve_direction = get_curve_direction_from_score(
            analysis["curve_score"]
        )

        if pass_curve_direction is not None:
            pass_curve_active = True
            pass_curve_start_time = now_sec
            pass_curve_exit_count = 0

    if not pass_curve_active:
        return action

    elapsed = now_sec - pass_curve_start_time

    if elapsed < PASS_CURVE_MIN_TIME:
        return get_pass_curve_action()

    if elapsed >= PASS_CURVE_MAX_TIME:
        recenter_direction = pass_curve_direction
        pass_curve_active = False
        pass_curve_direction = None
        pass_curve_exit_count = 0
        start_post_curve_recenter(
            now_sec,
            recenter_direction
        )
        return action

    if should_exit_pass_curve(analysis):
        recenter_direction = pass_curve_direction
        pass_curve_active = False
        pass_curve_direction = None
        pass_curve_exit_count = 0
        start_post_curve_recenter(
            now_sec,
            recenter_direction
        )
        return action

    return get_pass_curve_action()


def apply_post_curve_recenter(action, analysis, now_sec):
    global post_curve_recenter_active
    global post_curve_recenter_start_time
    global post_curve_recenter_exit_count
    global post_curve_recenter_direction
    global last_post_curve_recenter_end_time
    global post_curve_recenter_straight_exit_count
    global last_recenter_straight_hold_log_time

    if not ENABLE_POST_CURVE_RECENTER:
        return action

    if is_start_align_action(action):
        return action

    if not post_curve_recenter_active:
        return action

    near_offset = analysis["near_offset"]
    elapsed = now_sec - post_curve_recenter_start_time

    if near_offset is None:
        print_recenter_exit(
            "unknown",
            analysis,
            elapsed
        )
        finish_post_curve_recenter(
            now_sec
        )
        return action

    if is_post_curve_recenter_straight_fast_stable(analysis):
        post_curve_recenter_straight_exit_count += 1
    else:
        post_curve_recenter_straight_exit_count = 0

    if (
        post_curve_recenter_straight_exit_count
        >= POST_CURVE_RECENTER_STRAIGHT_EXIT_FRAMES
    ):
        print_recenter_exit(
            "straight_fast_exit",
            analysis,
            elapsed
        )
        finish_post_curve_recenter(
            now_sec
        )
        return action

    if should_force_exit_post_curve_recenter_on_straight(
        analysis,
        elapsed
    ):
        print_recenter_exit(
            "straight_max_time",
            analysis,
            elapsed
        )
        finish_post_curve_recenter(
            now_sec
        )
        return action

    if (
        POST_CURVE_RECENTER_STRAIGHT_FAST_EXIT
        and analysis["road_state"] == ROAD_STRAIGHT
        and elapsed >= POST_CURVE_RECENTER_STRAIGHT_MAX_TIME
    ):
        if (
            now_sec - last_recenter_straight_hold_log_time
            >= POST_CURVE_RECENTER_STRAIGHT_HOLD_LOG_INTERVAL
        ):
            print_recenter_hold(
                "straight_max_time_not_ready",
                analysis,
                elapsed
            )
            last_recenter_straight_hold_log_time = now_sec

    if elapsed > POST_CURVE_RECENTER_MAX_TIME:
        if not is_post_curve_recenter_stable(analysis):
            print_recenter_hold(
                "timeout_not_stable",
                analysis,
                elapsed
            )
            post_curve_recenter_start_time = now_sec
            post_curve_recenter_exit_count = 0
            post_curve_recenter_straight_exit_count = 0
            return get_post_curve_recenter_action(
                near_offset
            )

        print_recenter_exit(
            "timeout",
            analysis,
            elapsed
        )
        finish_post_curve_recenter(
            now_sec
        )
        return action

    if elapsed < POST_CURVE_RECENTER_MIN_TIME:
        return get_post_curve_recenter_action(
            near_offset
        )

    if is_post_curve_recenter_stable(analysis):
        post_curve_recenter_exit_count += 1
    else:
        post_curve_recenter_exit_count = 0

    if post_curve_recenter_exit_count >= POST_CURVE_RECENTER_REQUIRED_FRAMES:
        print_recenter_exit(
            "offset_stable",
            analysis,
            elapsed
        )
        finish_post_curve_recenter(
            now_sec
        )
        return action

    return get_post_curve_recenter_action(
        near_offset
    )


def is_post_curve_recenter_stable(analysis):
    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]
    curve_score = analysis["curve_score"]

    if near_offset is None or mid_offset is None or curve_score is None:
        return False

    return (
        abs(near_offset) <= POST_CURVE_RECENTER_EXIT_OFFSET
        and abs(mid_offset) <= POST_CURVE_RECENTER_EXIT_MID_OFFSET
        and abs(curve_score) <= POST_CURVE_RECENTER_EXIT_CURVE_SCORE
    )


def print_recenter_exit(reason, analysis, elapsed):
    print(
        "recenter_exit | reason:{} | road:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{} | elapsed:{:.3f} | stable_count:{} | direction:{}".format(
            reason,
            analysis["road_state"],
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            format_value(analysis["curve_score"]),
            analysis["point_count"],
            elapsed,
            post_curve_recenter_exit_count,
            post_curve_recenter_direction
        )
    )


def print_recenter_hold(reason, analysis, elapsed):
    print(
        "recenter_hold | reason:{} | road:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{} | elapsed:{:.3f} | stable_count:{} | direction:{}".format(
            reason,
            analysis["road_state"],
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            format_value(analysis["curve_score"]),
            analysis["point_count"],
            elapsed,
            post_curve_recenter_exit_count,
            post_curve_recenter_direction
        )
    )


def should_start_curve_delay(analysis):
    near_offset = analysis["near_offset"]
    curve_score = analysis["curve_score"]

    if near_offset is None or curve_score is None:
        return False

    return (
        abs(curve_score) >= CURVE_DELAY_TRIGGER_SCORE
        and abs(near_offset) <= CURVE_DELAY_NEAR_OFFSET_LIMIT
    )


def get_curve_delay_direction(curve_score):
    if curve_score < 0:
        return "left"

    if curve_score > 0:
        return "right"

    return None


def apply_curve_turn_delay(action, analysis, now_sec):
    global curve_delay_active
    global curve_delay_direction
    global curve_delay_start_time

    if not ENABLE_CURVE_TURN_DELAY:
        return action

    if is_start_align_action(action):
        return action

    if is_pass_curve_action(action):
        return action

    if is_post_curve_recenter_action(action):
        return action

    if is_straight_bias_guard_action(action):
        return action

    if is_continuous_steering_action(action):
        return action

    road_state = analysis["road_state"]

    if (
        not curve_delay_active
        and should_start_curve_delay(analysis)
    ):
        curve_delay_direction = get_curve_delay_direction(
            analysis["curve_score"]
        )

        if curve_delay_direction is not None:
            curve_delay_active = True
            curve_delay_start_time = now_sec

    if curve_delay_active:
        if now_sec - curve_delay_start_time <= CURVE_TURN_DELAY_TIME:
            if curve_delay_direction == "left":
                return "curve_delay_left"

            if curve_delay_direction == "right":
                return "curve_delay_right"

        curve_delay_active = False
        curve_delay_direction = None
        return action

    if road_state in {ROAD_STRAIGHT, ROAD_LOST}:
        curve_delay_active = False
        curve_delay_direction = None

    return action


def apply_curve_motion_hold(action, road_state, now_sec):
    global curve_hold_direction
    global curve_hold_start_time
    global curve_hold_last_seen_time

    if not ENABLE_CURVE_MOTION_HOLD:
        return action

    if is_start_align_action(action):
        return action

    if is_pass_curve_action(action):
        return action

    if is_post_curve_recenter_action(action):
        return action

    if is_continuous_steering_action(action):
        return action

    if is_curve_action(action):
        direction = get_action_direction(
            action
        )

        if direction is None:
            return action

        if curve_hold_direction is None:
            curve_hold_direction = direction
            curve_hold_start_time = now_sec
            curve_hold_last_seen_time = now_sec
        elif direction == curve_hold_direction:
            curve_hold_last_seen_time = now_sec
        else:
            curve_hold_direction = direction
            curve_hold_start_time = now_sec
            curve_hold_last_seen_time = now_sec

        if curve_hold_direction == "left":
            return "curve_hold_left"

        if curve_hold_direction == "right":
            return "curve_hold_right"

        return action

    if road_state == ROAD_LOST:
        if (
            curve_hold_direction is not None
            and now_sec - curve_hold_last_seen_time <= CURVE_HOLD_EXIT_LOST_TIME
        ):
            if curve_hold_direction == "left":
                return "curve_hold_left"

            if curve_hold_direction == "right":
                return "curve_hold_right"

        curve_hold_direction = None
        return action

    if now_sec - curve_hold_start_time > CURVE_MOTION_HOLD_TIME:
        curve_hold_direction = None

    return action


def get_lost_recovery_action(action, last_valid_action, last_valid_time, now_sec):
    if action != "stop_lost":
        return action

    if not ENABLE_LOST_RECOVERY:
        return action

    if now_sec - last_valid_time > LOST_RECOVERY_MAX_TIME:
        return action

    if "left" in last_valid_action:
        return "lost_recover_left"

    if "right" in last_valid_action:
        return "lost_recover_right"

    if last_valid_action == "forward":
        return "lost_recover_forward"

    return action


def apply_action_hold(action, last_action, last_action_time, now_sec):
    if (
        is_pass_curve_action(action)
        or is_post_curve_recenter_action(action)
        or is_start_align_action(action)
        or is_straight_bias_guard_action(action)
        or is_continuous_steering_action(action)
    ):
        if action != last_action:
            return action, now_sec

        return action, last_action_time

    if action != last_action and now_sec - last_action_time < ACTION_HOLD_TIME:
        return last_action, last_action_time

    if action != last_action:
        return action, now_sec

    return action, last_action_time


def apply_straight_edge_guard(action, analysis):
    global straight_edge_guard_active

    if not ENABLE_STRAIGHT_EDGE_GUARD:
        return action

    if pass_curve_active or post_curve_recenter_active:
        straight_edge_guard_active = False
        return action

    if analysis["road_state"] != ROAD_STRAIGHT:
        straight_edge_guard_active = False
        return action

    near_offset = analysis["near_offset"]

    if near_offset is None:
        straight_edge_guard_active = False
        return action

    if (
        not straight_edge_guard_active
        and abs(near_offset) >= STRAIGHT_EDGE_GUARD_OFFSET
    ):
        straight_edge_guard_active = True

    if straight_edge_guard_active:
        if abs(near_offset) <= STRAIGHT_EDGE_GUARD_RELEASE_OFFSET:
            straight_edge_guard_active = False
            return action

        if near_offset > 0:
            return "straight_edge_guard_right"

        if near_offset < 0:
            return "straight_edge_guard_left"

    return action


def log_straight_bias_guard_enter(direction, analysis):
    print(
        "straight_bias_guard_enter | direction:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{}".format(
            direction,
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            format_value(analysis["curve_score"]),
            analysis["point_count"]
        )
    )


def log_straight_bias_guard_exit(reason, analysis):
    print(
        "straight_bias_guard_exit | reason:{} | near:{} | mid:{} | far:{} | stable_count:{}".format(
            reason,
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            straight_bias_guard_stable_count
        )
    )


def is_pre_curve_transition(analysis):
    if not ENABLE_PRE_CURVE_TRANSITION_GUARD:
        return False

    if analysis["road_state"] != ROAD_STRAIGHT:
        return False

    if analysis["point_count"] < PRE_CURVE_TRANSITION_MIN_POINTS:
        return False

    curve_score = analysis["curve_score"]
    mid_offset = analysis["mid_offset"]
    far_offset = analysis["far_offset"]

    if curve_score is None or mid_offset is None or far_offset is None:
        return False

    if abs(curve_score) < STRAIGHT_CURVE_SCORE * PRE_CURVE_TRANSITION_SCORE_RATIO:
        return False

    if abs(far_offset) < PRE_CURVE_TRANSITION_MIN_FAR_OFFSET:
        return False

    if abs(mid_offset) < PRE_CURVE_TRANSITION_MIN_MID_OFFSET:
        return False

    if curve_score < 0:
        return far_offset < 0 and mid_offset < 0

    if curve_score > 0:
        return far_offset > 0 and mid_offset > 0

    return False


def log_pre_curve_transition_skip_bias(analysis):
    global last_pre_curve_transition_log_time

    now_sec = time.time()
    if now_sec - last_pre_curve_transition_log_time < PRE_CURVE_TRANSITION_LOG_INTERVAL:
        return

    print(
        "pre_curve_transition_skip_bias | road:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{}".format(
            analysis["road_state"],
            format_value(analysis["near_offset"]),
            format_value(analysis["mid_offset"]),
            format_value(analysis["far_offset"]),
            format_value(analysis["curve_score"]),
            analysis["point_count"]
        )
    )
    last_pre_curve_transition_log_time = now_sec


def apply_straight_bias_guard(action, analysis):
    global straight_bias_guard_active
    global straight_bias_guard_stable_count
    global straight_bias_guard_direction

    if not ENABLE_STRAIGHT_BIAS_GUARD:
        return action

    if pass_curve_active or post_curve_recenter_active:
        straight_bias_guard_active = False
        straight_bias_guard_stable_count = 0
        straight_bias_guard_direction = None
        return action

    if is_start_align_action(action):
        return action

    if is_pass_curve_action(action):
        return action

    if is_post_curve_recenter_action(action):
        return action

    road_state = analysis["road_state"]
    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]
    point_count = analysis["point_count"]

    if road_state != ROAD_STRAIGHT:
        if straight_bias_guard_active:
            log_straight_bias_guard_exit(
                "road_state_changed",
                analysis
            )
        straight_bias_guard_active = False
        straight_bias_guard_stable_count = 0
        straight_bias_guard_direction = None
        return action

    if near_offset is None or point_count < 5:
        if straight_bias_guard_active:
            log_straight_bias_guard_exit(
                "road_state_changed",
                analysis
            )
        straight_bias_guard_active = False
        straight_bias_guard_stable_count = 0
        straight_bias_guard_direction = None
        return action

    if abs(near_offset) >= STRAIGHT_EDGE_GUARD_OFFSET:
        if straight_bias_guard_active:
            log_straight_bias_guard_exit(
                "edge_guard_takeover",
                analysis
            )
        straight_bias_guard_active = False
        straight_bias_guard_stable_count = 0
        straight_bias_guard_direction = None
        return action

    if not straight_bias_guard_active:
        if abs(near_offset) < STRAIGHT_BIAS_ENTER_OFFSET:
            return action

        if is_pre_curve_transition(analysis):
            log_pre_curve_transition_skip_bias(
                analysis
            )
            return action

        straight_bias_guard_active = True
        straight_bias_guard_stable_count = 0

        if near_offset > 0:
            straight_bias_guard_direction = "right"
        else:
            straight_bias_guard_direction = "left"

        log_straight_bias_guard_enter(
            straight_bias_guard_direction,
            analysis
        )

    mid_offset_abs = None
    if mid_offset is not None:
        mid_offset_abs = abs(mid_offset)

    if (
        abs(near_offset) <= STRAIGHT_BIAS_EXIT_OFFSET
        and mid_offset_abs is not None
        and mid_offset_abs <= STRAIGHT_BIAS_MID_EXIT_OFFSET
    ):
        straight_bias_guard_stable_count += 1
        if straight_bias_guard_stable_count >= STRAIGHT_BIAS_REQUIRED_FRAMES:
            log_straight_bias_guard_exit(
                "offset_stable",
                analysis
            )
            straight_bias_guard_active = False
            straight_bias_guard_stable_count = 0
            straight_bias_guard_direction = None
            return action
    else:
        straight_bias_guard_stable_count = 0

    if near_offset > 0:
        straight_bias_guard_direction = "right"
        return "straight_bias_guard_right"

    if near_offset < 0:
        straight_bias_guard_direction = "left"
        return "straight_bias_guard_left"

    if straight_bias_guard_direction == "right":
        return "straight_bias_guard_right"

    if straight_bias_guard_direction == "left":
        return "straight_bias_guard_left"

    return action


def apply_straight_forward_lock(command, analysis):
    global last_forward_lock_log_time
    global straight_forward_lock_stable_count

    if not ENABLE_STRAIGHT_FORWARD_LOCK:
        straight_forward_lock_stable_count = 0
        return command

    if command is None:
        straight_forward_lock_stable_count = 0
        return command

    if analysis["road_state"] != ROAD_STRAIGHT:
        straight_forward_lock_stable_count = 0
        return command

    near_offset = analysis["near_offset"]
    mid_offset = analysis["mid_offset"]
    far_offset = analysis["far_offset"]
    curve_score = analysis["curve_score"]

    if (
        near_offset is None
        or mid_offset is None
        or far_offset is None
        or curve_score is None
    ):
        straight_forward_lock_stable_count = 0
        return command

    if (
        abs(near_offset) <= STRAIGHT_FORWARD_LOCK_NEAR_OFFSET
        and abs(mid_offset) <= STRAIGHT_FORWARD_LOCK_MID_OFFSET
        and abs(far_offset) <= STRAIGHT_FORWARD_LOCK_FAR_OFFSET
        and abs(curve_score) <= STRAIGHT_FORWARD_LOCK_CURVE_SCORE
    ):
        straight_forward_lock_stable_count += 1

        if straight_forward_lock_stable_count < STRAIGHT_FORWARD_LOCK_REQUIRED_FRAMES:
            return command

        weak_turn = 0.0
        if abs(near_offset) >= STRAIGHT_FORWARD_LOCK_WEAK_TURN_DEADZONE:
            weak_turn = clamp(
                near_offset * STRAIGHT_FORWARD_LOCK_WEAK_TURN_GAIN,
                -STRAIGHT_FORWARD_LOCK_WEAK_TURN_MAX,
                STRAIGHT_FORWARD_LOCK_WEAK_TURN_MAX
            )

        forward_speed = max(
            command["forward_speed"],
            STRAIGHT_FORWARD_LOCK_FORWARD_SPEED
        )

        now_sec = time.time()
        if now_sec - last_forward_lock_log_time >= FORWARD_LOCK_LOG_INTERVAL:
            print(
                "straight_forward_lock | near:{} | mid:{} | far:{} | curve:{} | stable_count:{} | forward:{:.3f} | weak_turn:{:.4f}".format(
                    format_value(near_offset),
                    format_value(mid_offset),
                    format_value(far_offset),
                    format_value(curve_score),
                    straight_forward_lock_stable_count,
                    forward_speed,
                    weak_turn
                )
            )
            last_forward_lock_log_time = now_sec

        return {
            "turn_speed": weak_turn,
            "forward_speed": forward_speed
        }

    straight_forward_lock_stable_count = 0
    return command


def publish_action(cmd_pub, action):
    global current_near_offset
    global current_analysis
    global last_steer_debug_print_time
    global last_recenter_cmd_log_time

    if action == "forward":
        publish_cmd(
            cmd_pub,
            0.0,
            -FORWARD_SPEED
        )
        return

    if action == "turn_left":
        publish_cmd(
            cmd_pub,
            -TURN_SPEED,
            0.0
        )
        return

    if action == "turn_right":
        publish_cmd(
            cmd_pub,
            TURN_SPEED,
            0.0
        )
        return

    if action == "straight_edge_guard_left":
        publish_cmd(
            cmd_pub,
            -STRAIGHT_EDGE_GUARD_TURN_SPEED,
            -STRAIGHT_EDGE_GUARD_FORWARD_SPEED
        )
        return

    if action == "straight_edge_guard_right":
        publish_cmd(
            cmd_pub,
            STRAIGHT_EDGE_GUARD_TURN_SPEED,
            -STRAIGHT_EDGE_GUARD_FORWARD_SPEED
        )
        return

    if action == "straight_bias_guard_left":
        publish_cmd(
            cmd_pub,
            -STRAIGHT_BIAS_TURN_SPEED,
            -STRAIGHT_BIAS_FORWARD_SPEED
        )
        return

    if action == "straight_bias_guard_right":
        publish_cmd(
            cmd_pub,
            STRAIGHT_BIAS_TURN_SPEED,
            -STRAIGHT_BIAS_FORWARD_SPEED
        )
        return

    if action == "continuous_steering":
        command = compute_continuous_steering(
            current_analysis
        )
        command = apply_straight_forward_lock(
            command,
            current_analysis
        )

        if command is None:
            motion_controller.reset_steering_smoothing()
            publish_single_stop(
                cmd_pub
            )
        else:
            smoothed_turn_speed = motion_controller.smooth_steering(
                command["turn_speed"]
            )
            rate_limited_turn_speed = apply_steering_rate_limit(
                smoothed_turn_speed
            )
            linear_x = rate_limited_turn_speed
            angular_z = -command["forward_speed"]
            near_offset = None
            curve_score = None

            if current_analysis is not None:
                near_offset = current_analysis["near_offset"]
                curve_score = current_analysis["curve_score"]

            now_sec = rospy.Time.now().to_sec()
            if now_sec - last_steer_debug_print_time >= STEER_DEBUG_INTERVAL:
                print(
                    "steer_debug | near:{} | curve:{} | raw:{:.4f} | smooth:{:.4f} | final_turn:{:.4f} | forward:{:.3f} | linear_x:{:.4f} | angular_z:{:.4f}".format(
                        format_value(near_offset),
                        format_value(curve_score),
                        command["turn_speed"],
                        smoothed_turn_speed,
                        rate_limited_turn_speed,
                        command["forward_speed"],
                        linear_x,
                        angular_z
                    )
                )
                last_steer_debug_print_time = now_sec
            publish_cmd(
                cmd_pub,
                linear_x,
                angular_z
            )
        return

    if action == "start_align_left":
        publish_cmd(
            cmd_pub,
            -START_ALIGN_TURN_SPEED,
            -START_ALIGN_FORWARD_SPEED
        )
        return

    if action == "start_align_right":
        publish_cmd(
            cmd_pub,
            START_ALIGN_TURN_SPEED,
            -START_ALIGN_FORWARD_SPEED
        )
        return

    if action == "start_align_turn_left":
        publish_cmd(
            cmd_pub,
            -START_ALIGN_TURN_SPEED,
            0.0
        )
        return

    if action == "start_align_turn_right":
        publish_cmd(
            cmd_pub,
            START_ALIGN_TURN_SPEED,
            0.0
        )
        return

    if action == "start_align_stop":
        publish_single_stop(
            cmd_pub
        )
        return

    if action in {"pass_curve_left", "pass_curve_right"}:
        command = compute_pass_curve_command()
        publish_cmd(
            cmd_pub,
            command["turn_speed"],
            -command["forward_speed"]
        )
        return

    if action in {"post_curve_recenter_left", "post_curve_recenter_right"}:
        command = compute_post_curve_recenter_command(
            action
        )
        command["turn_speed"] = smooth_post_curve_recenter_turn(
            command["turn_speed"]
        )
        now_sec = rospy.Time.now().to_sec()
        if now_sec - last_recenter_cmd_log_time >= POST_CURVE_RECENTER_CMD_LOG_INTERVAL:
            print(
                "recenter_cmd | curve:{} | boost:{:.3f} | turn:{:.4f} | forward:{:.3f}".format(
                    format_value(command.get("curve_score")),
                    command.get("boost", POST_CURVE_RECENTER_STEERING_BOOST),
                    command["turn_speed"],
                    command["forward_speed"]
                )
            )
            last_recenter_cmd_log_time = now_sec
        publish_cmd(
            cmd_pub,
            command["turn_speed"],
            -command["forward_speed"]
        )
        return

    if action == "curve_left":
        publish_cmd(
            cmd_pub,
            -CURVE_TURN_SPEED,
            -CURVE_FORWARD_SPEED
        )
        return

    if action == "curve_right":
        publish_cmd(
            cmd_pub,
            CURVE_TURN_SPEED,
            -CURVE_FORWARD_SPEED
        )
        return

    if action == "curve_preview_left":
        publish_cmd(
            cmd_pub,
            -CURVE_PREVIEW_TURN_SPEED,
            -CURVE_PREVIEW_ONLY_SPEED
        )
        return

    if action == "curve_preview_right":
        publish_cmd(
            cmd_pub,
            CURVE_PREVIEW_TURN_SPEED,
            -CURVE_PREVIEW_ONLY_SPEED
        )
        return

    if action == "curve_delay_left":
        publish_cmd(
            cmd_pub,
            -CURVE_DELAY_TURN_SPEED,
            -CURVE_DELAY_FORWARD_SPEED
        )
        return

    if action == "curve_delay_right":
        publish_cmd(
            cmd_pub,
            CURVE_DELAY_TURN_SPEED,
            -CURVE_DELAY_FORWARD_SPEED
        )
        return

    if action == "curve_hold_left":
        turn_speed = compute_curve_turn_speed(
            current_near_offset
        )
        publish_cmd(
            cmd_pub,
            -turn_speed,
            -CURVE_FORWARD_SPEED
        )
        return

    if action == "curve_hold_right":
        turn_speed = compute_curve_turn_speed(
            current_near_offset
        )
        publish_cmd(
            cmd_pub,
            turn_speed,
            -CURVE_FORWARD_SPEED
        )
        return

    if action == "curve_left_inner_guard":
        publish_cmd(
            cmd_pub,
            -CURVE_TURN_SPEED * INNER_CUT_TURN_SCALE,
            -CURVE_FORWARD_SPEED * INNER_CUT_FORWARD_SCALE
        )
        return

    if action == "curve_right_inner_guard":
        publish_cmd(
            cmd_pub,
            CURVE_TURN_SPEED * INNER_CUT_TURN_SCALE,
            -CURVE_FORWARD_SPEED * INNER_CUT_FORWARD_SCALE
        )
        return

    if action == "hard_curve_left":
        publish_cmd(
            cmd_pub,
            -CURVE_TURN_SPEED * HARD_CURVE_TURN_RATIO,
            -CURVE_FORWARD_SPEED * HARD_CURVE_FORWARD_RATIO
        )
        return

    if action == "hard_curve_right":
        publish_cmd(
            cmd_pub,
            CURVE_TURN_SPEED * HARD_CURVE_TURN_RATIO,
            -CURVE_FORWARD_SPEED * HARD_CURVE_FORWARD_RATIO
        )
        return

    if action == "lost_recover_left":
        publish_cmd(
            cmd_pub,
            -LOST_RECOVERY_TURN_SPEED,
            -LOST_RECOVERY_FORWARD_SPEED
        )
        return

    if action == "lost_recover_right":
        publish_cmd(
            cmd_pub,
            LOST_RECOVERY_TURN_SPEED,
            -LOST_RECOVERY_FORWARD_SPEED
        )
        return

    if action == "lost_recover_forward":
        publish_cmd(
            cmd_pub,
            0.0,
            -LOST_RECOVERY_FORWARD_SPEED
        )
        return

    if action == "search_left":
        publish_cmd(
            cmd_pub,
            -SEARCH_TURN_SPEED,
            0.0
        )
        return

    if action == "search_right":
        publish_cmd(
            cmd_pub,
            SEARCH_TURN_SPEED,
            0.0
        )
        return

    publish_single_stop(
        cmd_pub
    )


def format_value(value):
    if value is None:
        return "None"

    return "{:.3f}".format(
        value
    )


def draw_debug(frame, roi, mask, roi_rect, path_points, analysis):
    original_view = frame.copy()
    roi_view = roi.copy()
    mask_view = cv2.cvtColor(
        mask,
        cv2.COLOR_GRAY2BGR
    )

    x1 = roi_rect["x1"]
    y1 = roi_rect["y1"]
    x2 = roi_rect["x2"]
    y2 = roi_rect["y2"]

    cv2.rectangle(
        original_view,
        (x1, y1),
        (x2, y2),
        (0, 255, 255),
        2
    )

    roi_height, roi_width = roi.shape[:2]
    roi_center_x = roi_width // 2
    original_center_x = x1 + roi_center_x

    cv2.line(
        roi_view,
        (roi_center_x, 0),
        (roi_center_x, roi_height),
        (255, 0, 0),
        2
    )
    cv2.line(
        original_view,
        (original_center_x, y1),
        (original_center_x, y2),
        (255, 0, 0),
        2
    )

    draw_path_points(
        roi_view,
        path_points,
        offset_x=0,
        offset_y=0
    )
    draw_path_points(
        mask_view,
        path_points,
        offset_x=0,
        offset_y=0
    )
    draw_path_points(
        original_view,
        path_points,
        offset_x=x1,
        offset_y=y1
    )

    line_detected = analysis["point_count"] >= 3
    overlay_lines = [
        "line_detected: {}".format(line_detected),
        "road_state: {}".format(analysis["road_state"]),
        "near_offset: {}".format(format_value(analysis["near_offset"])),
        "curve_score: {}".format(format_value(analysis["curve_score"]))
    ]

    for index, text in enumerate(overlay_lines):
        cv2.putText(
            original_view,
            text,
            (20, 30 + index * 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )

    return original_view, roi_view, mask_view


def draw_panel_title(image, title):
    cv2.rectangle(
        image,
        (0, 0),
        (image.shape[1], 34),
        (0, 0, 0),
        -1
    )
    cv2.putText(
        image,
        title,
        (14, 24),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 255),
        2
    )

    return image


def build_debug_canvas(camera_frame, roi_frame, mask_frame):
    if len(mask_frame.shape) == 2:
        mask_bgr = cv2.cvtColor(
            mask_frame,
            cv2.COLOR_GRAY2BGR
        )
    else:
        mask_bgr = mask_frame

    left_width = 640
    canvas_height = 720
    right_width = 640
    right_panel_height = 360

    camera_resized = cv2.resize(
        camera_frame,
        (left_width, canvas_height)
    )
    roi_resized = cv2.resize(
        roi_frame,
        (right_width, right_panel_height)
    )
    mask_resized = cv2.resize(
        mask_bgr,
        (right_width, right_panel_height)
    )

    camera_resized = draw_panel_title(
        camera_resized,
        "Original"
    )
    roi_resized = draw_panel_title(
        roi_resized,
        "ROI"
    )
    mask_resized = draw_panel_title(
        mask_resized,
        "Mask"
    )

    right_column = np.vstack(
        [
            roi_resized,
            mask_resized
        ]
    )

    return np.hstack(
        [
            camera_resized,
            right_column
        ]
    )


def draw_path_points(image, path_points, offset_x=0, offset_y=0):
    if not path_points:
        return

    drawn_points = []

    for index, point in enumerate(path_points):
        x = int(point[0] + offset_x)
        y = int(point[1] + offset_y)

        radius = 6 if index < 2 else 4
        color = (0, 0, 255) if index < 2 else (0, 255, 0)

        cv2.circle(
            image,
            (x, y),
            radius,
            color,
            -1
        )

        drawn_points.append(
            (x, y)
        )

    if len(drawn_points) >= 2:
        cv2.polylines(
            image,
            [np.array(drawn_points, dtype=np.int32)],
            False,
            (255, 0, 255),
            2
        )


def process_frame(frame):
    roi, roi_rect = crop_roi(
        frame
    )
    mask = make_mask(
        roi
    )
    path_points = extract_path_points(
        mask
    )
    path_points = filter_continuous_path_points(
        path_points,
        roi.shape[1]
    )
    analysis = analyze_path_points(
        path_points,
        roi.shape[1]
    )

    return roi, mask, path_points, analysis, roi_rect


def print_startup_info():
    print("启动 line_follow_path_ros")
    print("图像话题:")
    print("  {}".format(IMAGE_TOPIC))
    print("  {}".format(COMPRESSED_IMAGE_TOPIC))
    print("cmd_vel topic: {}".format(CMD_VEL_TOPIC))
    print("ENABLE_CONTROL: {}".format(ENABLE_CONTROL))
    print("退出方式: ESC 或 Ctrl+C")
    print("核心速度参数:")
    print("  FORWARD_SPEED: {}".format(FORWARD_SPEED))
    print("  TURN_SPEED: {}".format(TURN_SPEED))
    print("  CURVE_FORWARD_SPEED: {}".format(CURVE_FORWARD_SPEED))
    print("  CURVE_TURN_SPEED: {}".format(CURVE_TURN_SPEED))
    print("  SEARCH_TURN_SPEED: {}".format(SEARCH_TURN_SPEED))
    print("  STEERING_BASE_FORWARD_SPEED: {}".format(STEERING_BASE_FORWARD_SPEED))
    print("  STEERING_MIN_FORWARD_SPEED: {}".format(STEERING_MIN_FORWARD_SPEED))
    print("MotionController config:")
    print("  near_gain: {}".format(motion_controller.steering_near_gain))
    print("  curve_gain: {}".format(motion_controller.steering_curve_gain))
    print("  max_turn_speed: {}".format(motion_controller.steering_max_turn_speed))
    print("  smoothing_alpha: {}".format(motion_controller.steering_smoothing_alpha))


def main():
    global cmd_pub_global
    global emergency_stop_done
    global current_near_offset
    global current_analysis
    global program_start_time
    global start_align_active
    global start_align_start_time
    global start_align_stable_count
    global start_align_frame_count
    global start_align_done
    global last_trusted_near_offset
    global path_jump_lost_latch
    global path_jump_lost_latch_start_time
    global path_jump_lost_latch_stable_count
    global last_path_jump_lost_log_time
    global last_debug_action

    print_startup_info()

    rospy.init_node(
        "line_follow_path_ros_node",
        anonymous=True
    )
    program_start_time = rospy.Time.now().to_sec()
    start_align_active = False
    start_align_start_time = program_start_time
    start_align_stable_count = 0
    start_align_frame_count = 0
    start_align_done = False
    path_jump_lost_latch = False
    path_jump_lost_latch_start_time = 0.0
    path_jump_lost_latch_stable_count = 0
    last_path_jump_lost_log_time = 0.0

    rospy.Subscriber(
        IMAGE_TOPIC,
        Image,
        image_callback,
        queue_size=1
    )
    rospy.Subscriber(
        COMPRESSED_IMAGE_TOPIC,
        CompressedImage,
        compressed_image_callback,
        queue_size=1
    )

    cmd_pub = rospy.Publisher(
        CMD_VEL_TOPIC,
        Twist,
        queue_size=1
    )
    cmd_pub_global = cmd_pub
    ros_backend.set_publisher(
        cmd_pub
    )

    atexit.register(
        atexit_stop
    )
    rospy.on_shutdown(
        lambda: emergency_stop(cmd_pub)
    )

    time.sleep(
        PUBLISHER_CONNECT_WAIT
    )

    if ENABLE_CONTROL:
        emergency_stop(
            cmd_pub,
            silent=True
        )
        emergency_stop_done = False

    cv2.namedWindow(
        WINDOW_DEBUG,
        cv2.WINDOW_NORMAL
    )
    cv2.resizeWindow(
        WINDOW_DEBUG,
        1280,
        720
    )

    rate = rospy.Rate(30)
    frame_count = 0
    last_print_time = 0.0
    last_action = "stop_lost"
    last_action_time = rospy.Time.now().to_sec()
    last_valid_action = "forward"
    last_valid_time = 0.0

    try:
        while not rospy.is_shutdown():
            now_sec = rospy.Time.now().to_sec()

            if latest_frame is None:
                motion_controller.reset_steering_smoothing()

                if ENABLE_CONTROL:
                    publish_single_stop(
                        cmd_pub
                    )

                if now_sec - last_print_time >= PRINT_INTERVAL:
                    print(
                        "road_state:{} | point_count:{} | near_offset:{} | mid_offset:{} | far_offset:{} | curve_score:{} | action:{}".format(
                            ROAD_LOST,
                            0,
                            "None",
                            "None",
                            "None",
                            "None",
                            "stop_lost"
                        )
                    )
                    last_print_time = now_sec

                rate.sleep()
                continue

            frame = latest_frame.copy()
            roi, mask, path_points, analysis, roi_rect = process_frame(
                frame
            )
            current_near_offset = analysis["near_offset"]
            current_analysis = analysis
            start_align_frame_count = frame_count

            if analysis["road_state"] == ROAD_LOST:
                motion_controller.reset_steering_smoothing()
                last_trusted_near_offset = None

            path_jump_blocked = False
            path_jump_latch_blocked = False

            if apply_path_jump_lost_latch(
                analysis,
                now_sec
            ):
                path_jump_latch_blocked = True
                action = "stop_lost"
            elif is_path_jump_suspicious(analysis):
                path_jump_blocked = True
                action = "stop_lost"
                start_path_jump_lost_latch(
                    now_sec
                )
            else:
                action = get_action(
                    analysis
                )

            if not path_jump_blocked and not path_jump_latch_blocked:
                action = apply_start_align_mode(
                    action,
                    analysis,
                    now_sec
                )
                if (
                    ENABLE_CONTINUOUS_STEERING
                    and not is_start_align_action(action)
                    and analysis["road_state"] in {
                        ROAD_STRAIGHT,
                        ROAD_SOFT_CURVE_LEFT,
                        ROAD_SOFT_CURVE_RIGHT,
                        ROAD_HARD_CURVE_LEFT,
                        ROAD_HARD_CURVE_RIGHT
                    }
                ):
                    action = "continuous_steering"

                if not is_start_align_action(action):
                    action = apply_straight_bias_guard(
                        action,
                        analysis
                    )

                if not is_start_align_action(action):
                    action = apply_straight_edge_guard(
                        action,
                        analysis
                    )

                action = apply_pass_curve_mode(
                    action,
                    analysis,
                    now_sec
                )
                action = apply_post_curve_recenter(
                    action,
                    analysis,
                    now_sec
                )
                action = apply_curve_turn_delay(
                    action,
                    analysis,
                    now_sec
                )
                action = apply_curve_motion_hold(
                    action,
                    analysis["road_state"],
                    now_sec
                )

            if (
                analysis["road_state"] != ROAD_LOST
                and is_valid_motion_action(action)
            ):
                last_valid_action = action
                last_valid_time = now_sec

            if not path_jump_blocked and not path_jump_latch_blocked:
                action = get_lost_recovery_action(
                    action,
                    last_valid_action,
                    last_valid_time,
                    now_sec
                )

            if (
                analysis["road_state"] != ROAD_LOST
                and not path_jump_blocked
                and not path_jump_latch_blocked
            ):
                action, last_action_time = apply_action_hold(
                    action,
                    last_action,
                    last_action_time,
                    now_sec
                )
            elif action != last_action:
                last_action_time = now_sec

            last_action = action

            if action != last_debug_action:
                print(
                    "state_switch | from:{} | to:{} | road:{} | near:{} | mid:{} | far:{} | curve:{} | point_count:{} | pass_active:{} | recenter_active:{}".format(
                        last_debug_action,
                        action,
                        analysis["road_state"],
                        format_value(analysis["near_offset"]),
                        format_value(analysis["mid_offset"]),
                        format_value(analysis["far_offset"]),
                        format_value(analysis["curve_score"]),
                        analysis["point_count"],
                        pass_curve_active,
                        post_curve_recenter_active
                    )
                )
                last_debug_action = action

            if ENABLE_CONTROL:
                publish_action(
                    cmd_pub,
                    action
                )

            if now_sec - last_print_time >= PRINT_INTERVAL:
                print(
                    "road_state:{} | point_count:{} | near_offset:{} | mid_offset:{} | far_offset:{} | curve_score:{} | action:{}".format(
                        analysis["road_state"],
                        analysis["point_count"],
                        format_value(analysis["near_offset"]),
                        format_value(analysis["mid_offset"]),
                        format_value(analysis["far_offset"]),
                        format_value(analysis["curve_score"]),
                        action
                    )
                )
                last_print_time = now_sec

            if frame_count % DISPLAY_EVERY_N_FRAMES == 0:
                original_view, roi_view, mask_view = draw_debug(
                    frame,
                    roi,
                    mask,
                    roi_rect,
                    path_points,
                    analysis
                )
                debug_canvas = build_debug_canvas(
                    original_view,
                    roi_view,
                    mask_view
                )
                cv2.imshow(
                    WINDOW_DEBUG,
                    debug_canvas
                )

                key = cv2.waitKey(1) & 0xFF

                if key == 27:
                    print("ESC 退出")
                    emergency_stop(
                        cmd_pub
                    )
                    break

                if cv2.getWindowProperty(WINDOW_DEBUG, cv2.WND_PROP_VISIBLE) < 1:
                    print("OpenCV 窗口关闭")
                    emergency_stop(
                        cmd_pub
                    )
                    break

            frame_count += 1
            rate.sleep()

    except KeyboardInterrupt:
        print("Ctrl+C 退出")
        emergency_stop(
            cmd_pub
        )

    finally:
        emergency_stop(
            cmd_pub
        )
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
