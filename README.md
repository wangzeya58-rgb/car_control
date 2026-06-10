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

## 使用说明

### 当前开发版本

本项目当前开发 / 测试环境：

```text
- Ubuntu 20.04
- ROS Noetic
- Python 3
- catkin 工作空间
```

原始测试工作空间示例为 `~/car_bag_ws`。这不是用户必须使用的路径；新用户可以使用常见的 `~/catkin_ws`，或自己的 catkin 工作空间路径。

### 本仓库包含什么

`car_control` 仓库主要包含上层控制与实验代码：

- FastAPI 接口：`app.py`
- Agent 控制层：`car_control_agent/`
- MotionController 运动控制层：`motion/`
- HTTP / ROS Backend 适配代码
- 巡线程序：`car_control_ros/line_follow_path_ros.py`
- 测试脚本：`tests/`
- 项目文档：`docs/`

### 本仓库不包含什么

为了避免上传大文件和历史构建产物，本仓库不包含：

- `yolov8n.pt` 模型权重
- STM32 / ESP32 底层固件源码
- Python 虚拟环境
- 历史日志、视频、bag、CSV

本仓库在 `external_ros/ymtec_diffcar/` 和 `external_ros/mini_laser_driver/` 中提供当前实车测试使用的 ROS 包最小副本，包括底盘 launch、`cmd_vel_remap.py`、摄像头发布脚本、底盘串口节点源码和雷达驱动源码。

### 为什么需要 catkin 工作空间

ROS Noetic 的包需要放在 catkin 工作空间中编译和索引。`external_ros/ymtec_diffcar/` 和 `external_ros/mini_laser_driver/` 只是随仓库保存的 ROS package 副本，不会自动被 ROS 找到。

因此不能直接在 `car_control` 目录里执行：

```zsh
roslaunch ymtec_diffcar ymtec_diffcar.launch
```

除非你的 ROS 环境已经能通过 `source ~/catkin_ws/devel/setup.zsh` 找到 `ymtec_diffcar` 包。

### 外部 ROS 底盘包副本

本仓库在 `external_ros/ymtec_diffcar/` 中提供当前实车测试使用的 `ymtec_diffcar` ROS 包最小副本，并在 `external_ros/mini_laser_driver/` 中提供当前完整 launch 默认依赖的雷达驱动包副本。

注意：这些目录只是随仓库保存的 ROS package 副本，不能直接在 `car_control` 根目录中通过 `roslaunch ymtec_diffcar ymtec_diffcar.launch` 使用。ROS 的 `roslaunch ymtec_diffcar ymtec_diffcar.launch` 需要在 catkin 工作空间中找到 `ymtec_diffcar` package，同时当前完整 launch 还需要找到 `mini_laser_driver` package。

普通用户推荐复制方式：

```bash
# 1. 创建 catkin 工作空间
mkdir -p ~/catkin_ws/src

# 2. 将本仓库提供的 ROS 包副本复制到 catkin_ws/src
cd ~/car_control
cp -r external_ros/ymtec_diffcar ~/catkin_ws/src/ymtec_diffcar
cp -r external_ros/mini_laser_driver ~/catkin_ws/src/mini_laser_driver

# 3. 编译工作空间
cd ~/catkin_ws
catkin_make

# 4. 加载 ROS 环境
source /opt/ros/noetic/setup.zsh
source ~/catkin_ws/devel/setup.zsh

# 5. 启动底盘 launch
roslaunch ymtec_diffcar ymtec_diffcar.launch
```

开发者也可以使用软链接方式：

```bash
mkdir -p ~/catkin_ws/src
ln -s ~/car_control/external_ros/ymtec_diffcar ~/catkin_ws/src/ymtec_diffcar
ln -s ~/car_control/external_ros/mini_laser_driver ~/catkin_ws/src/mini_laser_driver

cd ~/catkin_ws
catkin_make
source /opt/ros/noetic/setup.zsh
source ~/catkin_ws/devel/setup.zsh
roslaunch ymtec_diffcar ymtec_diffcar.launch
```

复制方式更适合普通用户。软链接方式适合开发者，因为 `external_ros/ymtec_diffcar` 和 `external_ros/mini_laser_driver` 更新后，catkin 工作空间中会同步生效。

### mini_laser_driver 说明

`ymtec_diffcar.launch` 中包含雷达启动：

```xml
<include file="$(find mini_laser_driver)/launch/mini_laser.launch" />
```

因此，当前完整 `ymtec_diffcar.launch` 默认依赖 `mini_laser_driver`，运行完整 launch 前需要在同一个 catkin 工作空间中准备该包。

如果没有 `mini_laser_driver`，启动完整 `ymtec_diffcar.launch` 时雷达 include 会失败。可以选择：

1. 按上面的步骤复制或软链接 `external_ros/mini_laser_driver/`。
2. 后续新增一个不包含雷达 include 的 `no_lidar` launch。
3. 临时手动注释掉 `ymtec_diffcar.launch` 中的雷达 include。

本次仓库只提供完整 launch 所需的 ROS 包副本，暂不新增 `no_lidar` launch。

### YOLO 模型文件下载与放置

本仓库通过 `.gitignore` 排除了 `*.pt`，因此 GitHub 中不会包含 `yolov8n.pt`。

如果需要运行 YOLO 相关程序，需要用户自行准备 `yolov8n.pt`。

方法 1：使用 Ultralytics 自动下载：

```bash
pip install ultralytics

cd ~/car_control
python3 - <<'PY'
from ultralytics import YOLO
YOLO("yolov8n.pt")
PY
```

执行后，当前目录下应生成或缓存 `yolov8n.pt`。检查：

```bash
ls -lh yolov8n.pt
```

当前历史代码可能按不同工作目录查找模型，因此建议先放置三份：

```bash
cd ~/car_control

# 根目录模型，供根目录历史融合入口或手动测试使用
cp yolov8n.pt ./yolov8n.pt

# ROS 目录模型，供 car_control_ros 相关 YOLO 代码使用
cp yolov8n.pt car_control_ros/yolov8n.pt

# HTTP 目录模型，供 car_control_http 相关 YOLO 代码使用
cp yolov8n.pt car_control_http/yolov8n.pt
```

如果你已经在根目录有 `yolov8n.pt`，执行后两条即可：

```bash
cp yolov8n.pt car_control_ros/yolov8n.pt
cp yolov8n.pt car_control_http/yolov8n.pt
```

后续建议统一模型路径到 `models/yolov8n.pt`，但当前版本为了兼容历史入口，暂时保留不同目录的模型放置说明。

### 实车运行前需要准备的外部依赖

如果要运行 ROS 实车巡线或 FastAPI ROS 控制，需要先准备：

- ROS Noetic
- 一个 catkin 工作空间，例如 `~/catkin_ws`
- `external_ros/ymtec_diffcar/` 副本已复制或软链接到 catkin 工作空间的 `src/ymtec_diffcar`
- `external_ros/mini_laser_driver/` 副本已复制或软链接到 catkin 工作空间的 `src/mini_laser_driver`
- YOLO 模型权重 `yolov8n.pt`，按需要放到对应运行目录

`cmd_vel_remap.py` 的作用是接收标准 ROS 语义的 `/cmd_vel_raw`，再转成当前底盘实际使用的 `/cmd_vel`。当前 FastAPI 运动入口依赖这条链路：

```text
FastAPI / Agent
↓
MotionController
↓
/cmd_vel_raw
↓
cmd_vel_remap.py
↓
/cmd_vel
↓
底盘
```

### 推荐启动顺序

ROS 实车运行建议顺序：

1. 启动 `roscore`。
2. `source /opt/ros/noetic/setup.zsh`。
3. 将 `external_ros/ymtec_diffcar/` 和 `external_ros/mini_laser_driver/` 复制或软链接到 `~/catkin_ws/src/`，并执行 `catkin_make`。
4. `source ~/catkin_ws/devel/setup.zsh`，按你的实际工作空间路径替换。
5. 启动底盘 launch：`roslaunch ymtec_diffcar ymtec_diffcar.launch`。
6. 确认 `/cmd_vel`、`/cmd_vel_raw`、`/usb_cam/image_raw`、`/scan` 等话题存在。
7. 再启动本仓库中的巡线、FastAPI 或 Agent 程序。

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
