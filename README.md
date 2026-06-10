# car_control

## 项目简介

当前项目是一个 AI 机器人 Agent 平台，用于把键盘、语音、规则解析、LLM 解析、HTTP 控制、ROS 控制、YOLO 感知和 ESP32 固件控制整合到同一个机器人实验工程中。

当前支持：

- HTTP 与 ROS 双 Backend
- 键盘与语音输入
- 本地规则与 LLM 混合解析
- ESP32 HTTP 小车控制
- WS2812 灯带控制
- ROS `/cmd_vel` 控制
- YOLO 视觉检测与后续 AI 模块扩展

HTTP 模式主要用于连接 ESP32 热点后的离线控制场景。ROS 模式主要用于有线实验和具备外部网络的 LLM 场景。

当前工程状态、巡线状态记录和后续开发边界见：

```text
docs/car_control_project_status.md
```

## 路径说明

本文档中的 `~/car_control` 是项目目录示例路径；如果你的项目不在该目录，请替换为自己的项目路径。

本文档中的 `~/car_bag_ws` 是 ROS 工作空间示例路径；如果你的 ROS 工作空间不同，请替换为自己的 catkin 工作空间路径，例如 `~/catkin_ws`。

文档中涉及的 `/home/zyw/...` 为原始开发环境或历史测试记录，不作为用户必须使用的路径。

## 保留的硬件调试 / 历史实验脚本

以下根目录脚本当前保留，但不作为当前主运行入口：

- `camera_ros.py`：相机调试保留脚本，用于单独测试 ROS 摄像头订阅、显示或图像链路。
- `lidar_ros.py`：雷达调试保留脚本，用于单独测试 `/scan` 雷达数据。
- `main_fusion_ros.py`：历史视觉 / 雷达融合实验入口，保留为旧融合实验参考。

当前推荐入口以巡线主文件、FastAPI 和 Agent 入口为准；后续如要重启融合能力，应重新设计为独立模块或 Agent Skill。

## 当前整体架构

### 输入层

输入层负责把用户意图转换成文本命令。

- 键盘输入：`input()`
- 语音输入：`car_control_agent/voice_input.py`
- HTTP Agent：支持键盘和语音
- ROS Agent：支持键盘和语音

语音输入使用本地离线 `faster-whisper + sounddevice`，不依赖在线语音服务。

### Skill层

Skill 层位于：

```text
car_control_agent/robot_skill_api.py
```

它为上层 Agent 提供统一技能接口，隔离自然语言解析和底层控制细节。

当前技能包括：

- `set_led_color`
- `follow_target`
- `search_target`
- `stop_robot`
- `move_forward_short`
- `turn_left_short`
- `turn_right_short`
- `get_robot_status`

### Backend层

Backend 层负责把 Skill 转换为具体执行方式。

HTTP Backend：

```text
car_control_agent/backend_http.py
car_control_agent/led_api_http.py
```

ROS Backend：

```text
car_control_agent/backend_ros.py
```

### 执行层

执行层包括 ESP32 固件、ROS 控制节点、YOLO 感知模块和行为决策模块。

ESP32 执行接口：

- `/control?linear=xx&angular=xx`
- `/led?color=xxx`
- `/capture`
- `/stream`
- `/scan`

ROS 执行接口：

- `/cmd_vel`
- `/usb_cam/image_raw`
- `/scan`

YOLO / 行为模块：

- `car_control_http/vision_yolo_http.py`
- `car_control_ros/vision_yolo_ros.py`
- `car_control_http/behavior_http.py`
- `car_control_ros/behavior_fusion.py`

## 当前目录结构

```text
car_control/
├── README.md
├── requirements_voice.txt
├── RUN_COMMANDS.md
├── CURRENT_FUNCTIONS.md
├── car_control_agent/
├── car_control_http/
├── car_control_ros/
├── car_control_ros_stable_20260507/
├── esp32_src/
├── docs/
├── models/
├── logs/
├── .venv_voice39/
└── yolov8n.pt
```

说明：

- `RUN_COMMANDS.md` 和 `CURRENT_FUNCTIONS.md` 的主要内容已整合到当前 README，暂时保留作为历史说明。
- `models/` 用于后续模型文件整理。
- `logs/` 用于后续统一日志整理。
- `docs/` 用于后续扩展文档。

## 当前功能状态

### HTTP

HTTP Agent 当前状态：

- 支持键盘输入
- 支持语音输入
- 使用本地规则解析
- 不调用 LLM
- 支持 ESP32 HTTP 控制
- 支持 WS2812 灯带控制

HTTP 模式适合电脑连接 ESP32 热点时使用。此时电脑通常没有外部网络，所以不会调用 Qwen。

### ROS

ROS Agent 当前状态：

- 支持键盘输入
- 支持语音输入
- Qwen 优先解析
- Qwen 失败后 fallback 到本地规则
- 使用 ROS Backend
- 通过 ROS 控制小车动作

ROS 模式适合有线实验和具备外部网络的场景。

## 当前支持命令

灯带控制：

```text
红灯 / 红色 / 紅燈 / 紅色 / red
绿灯 / 绿色 / 綠燈 / 綠色 / green
蓝灯 / 蓝色 / 藍燈 / 藍色 / blue
黄灯 / 黄色 / 黃燈 / 黃色 / yellow
紫灯 / 紫色 / 紫燈 / purple
关灯 / 灯关掉 / 關燈 / 燈關掉 / off
```

运动控制：

```text
前进 / 往前 / 向前 / forward
左转 / 向左 / left
右转 / 向右 / right
停止 / 停 / 别动 / stop
```

目标任务：

```text
找人
找瓶子
找椅子
找背包
找杯子
跟着人
跟随人
追踪人
状态
```

目标类别：

```text
person / 人 / 人体 / 行人
bottle / 瓶子 / 水瓶
chair / 椅子
backpack / 背包 / 书包
cup / 杯子
```

## 当前推荐启动方式

### HTTP Agent

HTTP Agent 支持键盘和语音输入，固定使用本地规则解析，不调用 LLM。

```bash
cd ~/car_control
python3 car_control_agent/main_agent_http.py
```

### ROS Agent

ROS Agent 支持键盘和语音输入，使用 Qwen 优先解析，失败后 fallback 到本地规则。

```bash
cd ~/car_control
python3 car_control_agent/main_agent_ros.py
```

### ROS Launch 启动流程

ROS 实机运行前建议按下面顺序启动。当前 shell 使用 `zsh`，所以优先使用 `setup.zsh`。

#### 1. 连接硬件

确认小车和电脑连接正常：

- 底盘控制串口：`/dev/ttyACM0`
- 雷达串口：`/dev/ttyUSB0`
- 摄像头话题由 `ymtec_diffcar.launch` 中的 `cam_pub.py` 发布

检查串口：

```zsh
ls /dev/ttyACM0
ls /dev/ttyUSB0
```

#### 2. 终端 1：启动 roscore

先启动 ROS Master：

```zsh
source /opt/ros/noetic/setup.zsh
roscore
```

保持这个终端不要关闭。

#### 3. 终端 2：启动 ROS 底盘、摄像头、雷达 launch

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
roslaunch ymtec_diffcar ymtec_diffcar.launch
```

这个 launch 当前包含：

- `usb_to_ros_node`：连接底盘串口 `/dev/ttyACM0`
- `cmd_vel_remap.py`：速度话题映射修正
- `cam_pub.py`：发布 `/usb_cam/image_raw`
- `mini_laser.launch`：启动雷达，发布 `/scan`

保持这个终端不要关闭。该 launch 是小车 ROS 运行的基础，后续巡线、ROS Agent 都依赖它提供 `/cmd_vel`、`/usb_cam/image_raw` 和 `/scan`。

#### 4. 终端 3：检查 ROS 话题

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
rostopic list
rostopic hz /usb_cam/image_raw
rostopic hz /scan
```

重点确认：

- `/usb_cam/image_raw` 有频率
- `/scan` 有频率
- `/cmd_vel` 存在

#### 5. 终端 4：启动视觉巡线

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
cd ~/car_control
python3 -m car_control_ros.line_follow_path_ros
```

需要实时输出时：

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
cd ~/car_control
PYTHONUNBUFFERED=1 python3 -u -m car_control_ros.line_follow_path_ros
```

需要保存完整日志时，优先使用 `script`：

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
cd ~/car_control
script -f ./line_follow_test_$(date +%Y%m%d_%H%M%S).log -c "PYTHONUNBUFFERED=1 python3 -u -m car_control_ros.line_follow_path_ros"
```

不要使用 `tee` 管道方式保存实车测试日志，例如不要使用：

```zsh
python3 -u -m car_control_ros.line_follow_path_ros 2>&1 | tee xxx.log
```

原因：`tee` 是管道方式，可能影响 ROS / Python 程序对 `Ctrl+C` 的处理。实车测试中，`Ctrl+C` 必须可靠触发程序内部的紧急停车逻辑，因此优先使用普通启动命令或 `script` 记录完整日志。

巡线窗口会显示：

- `Line Follow Debug`
- 左侧 Original
- 右侧 ROI 和 Mask

退出方式：

- 按 `ESC`
- 或 `Ctrl+C`

程序退出时会执行紧急停车。

#### 6. 可选：启动 ROS Agent

如果需要通过键盘或语音命令控制 ROS Backend：

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
cd ~/car_control
python3 car_control_agent/main_agent_ros.py
```

#### 7. 常见问题检查

如果摄像头窗口没有画面：

```zsh
rostopic hz /usb_cam/image_raw
```

如果显示 `no new messages`，说明 `cam_pub.py` 没有正常发布图像，需要回到终端 1 查看 `ymtec_diffcar.launch` 输出。

如果底盘不动：

```zsh
rostopic echo /cmd_vel
```

如果 `/cmd_vel` 有输出但车不动，优先检查：

- `/dev/ttyACM0` 是否存在
- `usb_to_ros_node` 是否启动成功
- 串口权限是否正常
- launch 输出中是否有串口报错

如果雷达无数据：

```zsh
rostopic hz /scan
```

如果 `/scan` 没频率，检查 `/dev/ttyUSB0` 和 `mini_laser.launch` 输出。

### HTTP 测试入口

```bash
cd ~/car_control
python3 car_control_agent/test.py
```

### ROS 视觉雷达融合（历史实验入口）

`main_fusion_ros.py` 为早期视觉 / 雷达融合实验入口，当前不作为推荐主入口。
当前运动入口以 `app.py`、Agent 入口和巡线主文件 `car_control_ros/line_follow_path_ros.py` 为准。

```bash
cd ~/car_control/car_control_ros
python3 main_fusion_ros.py
```

## 当前环境说明

语音环境：

```text
.venv_voice39
```

说明：

- Whisper 使用 `.venv_voice39`
- HTTP 与 ROS 语音模式都依赖该 venv
- `requirements_voice.txt` 由该 venv 的 `pip freeze` 生成
- Whisper `small` 模型已在本机缓存，可离线加载
- 如果你使用其它虚拟环境，请替换为自己的 Python / venv 路径。
- `VOICE_INPUT_DEVICE` 支持切换不同麦克风设备

语音输入设备配置位于：

```text
car_control_agent/config_agent.py
```

配置示例：

```python
VOICE_INPUT_DEVICE = None
VOICE_INPUT_DEVICE = 23
```

含义：

- `None`：自动选择默认输入设备
- 整数：固定 sounddevice 输入设备编号

## 当前开发状态

当前状态：

- HTTP 版已实机验证
- ROS 版输入层已接入
- 语音输入已接入 HTTP/ROS
- HTTP 模式不调用 LLM
- ROS 模式 Qwen 优先，失败后本地规则 fallback
- ESP32 固件已支持 `/led` 接口和 WS2812 manual override
- 当前主要问题是语音识别稳定性依赖麦克风质量

下一阶段：

- Web Server / Frontend API 封装
- Agent 状态接口标准化
- 语音命令纠错与命令词匹配
- YOLO 与 Agent 状态更深度联动
- HTTP/ROS 统一任务调度接口
