import time

try:
    import rospy
    from geometry_msgs.msg import Twist
    ROS_AVAILABLE = True
except Exception as e:
    print("ROS 导入失败，进入模拟模式:", e)
    ROS_AVAILABLE = False


FORWARD_SPEED = 0.05
TURN_SPEED = 0.03

_pub = None
_ros_inited = False

last_action = "stop"
current_mode = "manual"
light_color = "off"


def init_ros():
    global _pub, _ros_inited

    if not ROS_AVAILABLE:
        print("[模拟模式] ROS 不可用，不发布 /cmd_vel")
        return

    if not _ros_inited:
        rospy.init_node("front_api_backend", anonymous=True, disable_signals=True)
        _pub = rospy.Publisher("/cmd_vel", Twist, queue_size=10)
        time.sleep(0.5)
        _ros_inited = True
        print("[ROS] front_api_backend 已初始化，发布 /cmd_vel")


def publish_cmd(linear_x: float, angular_z: float):
    if not ROS_AVAILABLE:
        print(f"[模拟发布] linear.x={linear_x}, angular.z={angular_z}")
        return

    init_ros()

    msg = Twist()
    msg.linear.x = linear_x
    msg.angular.z = angular_z
    _pub.publish(msg)

    print(f"[ROS发布] /cmd_vel linear.x={linear_x}, angular.z={angular_z}")


def stop():
    global last_action
    publish_cmd(0.0, 0.0)
    last_action = "stop"


def forward():
    global last_action
    publish_cmd(0.0, -FORWARD_SPEED)
    last_action = "forward"


def backward():
    global last_action
    publish_cmd(0.0, FORWARD_SPEED)
    last_action = "backward"


def rotate_left():
    global last_action
    publish_cmd(-TURN_SPEED, 0.0)
    last_action = "rotate_left"


def rotate_right():
    global last_action
    publish_cmd(TURN_SPEED, 0.0)
    last_action = "rotate_right"


def do_move(action: str):
    print("[控制动作]", action)

    if action == "forward":
        forward()
    elif action == "backward":
        backward()
    elif action == "rotate_left":
        rotate_left()
    elif action == "rotate_right":
        rotate_right()
    elif action == "stop":
        stop()
    else:
        raise ValueError(f"未知动作: {action}")


def set_light(color: str):
    global light_color
    light_color = color
    print(f"[灯光状态] light_color = {color}")


def set_mode(mode: str):
    global current_mode
    current_mode = mode
    print(f"[模式切换] current_mode = {mode}")


def get_status():
    return {
        "ros_available": ROS_AVAILABLE,
        "mode": current_mode,
        "last_action": last_action,
        "light_color": light_color
    }