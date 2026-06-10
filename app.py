"""
app.py

最简前端联调版：
只验证 前端 -> FastAPI -> MotionController
-> FastApiRosMotionBackend -> ROS /cmd_vel_raw -> 底盘执行 的控制链路。

启动：
source /opt/ros/noetic/setup.zsh
uvicorn app:app --host 0.0.0.0 --port 8000
"""

import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from motion.motion_controller import MotionController

try:
    import rospy
    from geometry_msgs.msg import Twist
    ROS_AVAILABLE = True
except Exception as e:
    print("[app.py] ROS 导入失败:", e)
    ROS_AVAILABLE = False


app = FastAPI()

# 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MoveRequest(BaseModel):
    action: str


# FastAPI 短动作测试参数；方向语义由 MotionController 和 backend adapter 处理。
FORWARD_SPEED = 0.12
TURN_SPEED = 0.03
MOVE_DURATION = 2.0

_pub = None
_ros_inited = False
last_action = "stop"


def init_ros():
    global _pub, _ros_inited

    if not ROS_AVAILABLE:
        print("[app.py] ROS 不可用，不能发布 /cmd_vel_raw")
        return

    if not _ros_inited:
        rospy.init_node("front_api_backend", anonymous=True, disable_signals=True)
        _pub = rospy.Publisher("/cmd_vel_raw", Twist, queue_size=10)
        time.sleep(0.5)
        _ros_inited = True
        print("[app.py] ROS 已初始化，发布话题：/cmd_vel_raw")


def publish_cmd(linear_x: float, angular_z: float):
    """
    直接翻译：
    发布一条标准 ROS cmd_vel 语义到 /cmd_vel_raw。

    ymtec_diffcar.launch 中的 cmd_vel_remap.py 会把 /cmd_vel_raw
    转换为底盘设备 raw 语义并发布到 /cmd_vel。
    """
    if not ROS_AVAILABLE:
        print(f"[模拟发布] linear.x={linear_x}, angular.z={angular_z}")
        return

    init_ros()

    msg = Twist()
    msg.linear.x = linear_x
    msg.angular.z = angular_z
    _pub.publish(msg)

    print(f"[ROS发布] /cmd_vel_raw linear.x={linear_x}, angular.z={angular_z}")


class FastApiRosMotionBackend:
    """
    给 MotionController 提供 FastAPI ROS 发布适配。

    MotionController 使用封装层语义：
        forward/backward 走 linear_x
        left/right 走 angular_z

    这里发布到 /cmd_vel_raw，使用标准 ROS cmd_vel 语义：
        linear.x   前进 / 后退
        angular.z  左转 / 右转

    ymtec_diffcar.launch 中的 cmd_vel_remap.py 再转为 /cmd_vel 设备 raw。
    """

    def publish_cmd(self, linear_x, angular_z):
        cmd_linear_x = linear_x
        cmd_angular_z = angular_z
        publish_cmd(
            cmd_linear_x,
            cmd_angular_z
        )
        return True

    def stop(self):
        publish_cmd(
            0.0,
            0.0
        )
        return True


_motion_backend = FastApiRosMotionBackend()
_motion_controller = MotionController(
    backend_type="ros",
    backend=_motion_backend,
    default_forward_speed=FORWARD_SPEED,
    default_backward_speed=FORWARD_SPEED,
    default_turn_speed=TURN_SPEED
)


def stop_robot():
    global last_action
    _motion_controller.stop()
    last_action = "stop"


def move_forward():
    global last_action
    _motion_controller.move_forward(
        duration=MOVE_DURATION
    )
    last_action = "forward"


def move_backward():
    global last_action
    _motion_controller.move_backward(
        duration=MOVE_DURATION
    )
    last_action = "backward"


def rotate_left():
    global last_action
    _motion_controller.turn_left(
        duration=MOVE_DURATION
    )
    last_action = "rotate_left"


def rotate_right():
    global last_action
    _motion_controller.turn_right(
        duration=MOVE_DURATION
    )
    last_action = "rotate_right"


def do_move(action: str):
    print("[app.py] 收到前端动作:", action)

    if action == "forward":
        move_forward()
    elif action == "backward":
        move_backward()
    elif action == "rotate_left":
        rotate_left()
    elif action == "rotate_right":
        rotate_right()
    elif action == "stop":
        stop_robot()
    else:
        raise ValueError(f"未知动作: {action}")


@app.get("/api/ros/status")
def status():
    return {
        "success": True,
        "message": "simple ROS control backend is running",
        "ros_available": ROS_AVAILABLE,
        "last_action": last_action
    }


@app.post("/api/ros/move")
def move(req: MoveRequest):
    allowed_actions = [
        "forward",
        "backward",
        "rotate_left",
        "rotate_right",
        "stop"
    ]

    if req.action not in allowed_actions:
        return {
            "success": False,
            "message": f"unsupported action: {req.action}",
            "last_action": last_action
        }

    do_move(req.action)

    return {
        "success": True,
        "action": req.action,
        "last_action": last_action
    }


@app.post("/api/ros/stop")
def stop():
    stop_robot()
    return {
        "success": True,
        "message": "robot stopped",
        "last_action": last_action
    }
