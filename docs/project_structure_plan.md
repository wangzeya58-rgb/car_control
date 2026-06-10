# car_control 工程结构整理计划

## 当前工程存在的问题

当前工程已经包含 HTTP 控制、ROS 控制、Agent、语音输入、YOLO 感知、雷达融合、巡线控制和 ESP32 固件，但目录结构仍然带有明显实验阶段特征。

主要问题：

- 根目录存在多个旧脚本和测试脚本。`camera_ros.py`、`lidar_ros.py`、`main_fusion_ros.py` 当前暂时保留在根目录，作为硬件调试 / 历史实验脚本，不作为当前推荐入口；其它已确认低风险旧脚本可进入归档流程。
- ROS 主线、HTTP 主线、Agent 主线和测试脚本混在不同历史目录中。
- `car_control_ros/line_follow_path_ros.py` 当前是成功巡线版本，但同时包含图像订阅、路径点识别、状态机、运动控制、显示和安全停车，职责较重。
- `car_control_ros/line_follow_ros.py` 是巡线备份文件 / 历史保留版本，不作为当前推荐启动入口，但必须保留。
- `car_control_ros_stable_20260507/` 是历史备份目录，但目前与主线目录平级，容易误认为仍是当前开发目录。
- YOLO 模型文件在根目录、HTTP、ROS、stable 目录中重复存在。
- Backend、Skill、Agent、Motion、Perception 的边界已经出现，但还没有在目录层面明确表达。

## 新目录结构设计

目标结构：

```text
car_control/
├── backend/
├── motion/
├── perception/
├── skills/
├── agent/
├── examples/
├── tests/
├── archive/
├── docs/
├── car_control_agent/
├── car_control_ros/
├── car_control_http/
└── esp32_src/
```

说明：

- 第一阶段只新建目标目录和说明文件。
- 不移动现有代码。
- 不修改现有 Python 功能逻辑。
- 保持当前可运行入口不变。

## 每一层职责

### backend

负责不同通信后端的适配。

未来内容：

- HTTP Backend。
- ROS Backend。
- ESP32 HTTP 控制接口。
- ROS `/cmd_vel` 控制封装。
- LED 控制后端。

候选迁移文件：

- `car_control_agent/backend_http.py`
- `car_control_agent/backend_ros.py`
- `car_control_http/car_api_http.py`
- `car_control_ros/car_api_ros.py`
- `car_control_agent/led_api_http.py`

### motion

负责运动控制、巡线控制、速度控制、安全停车。

未来内容：

- `motion_controller.py`
- 巡线控制状态机。
- continuous steering 控制模型。
- PASS_CURVE / POST_CURVE_RECENTER / START_ALIGN 等运动策略。
- 安全停车和速度输出策略。

候选迁移文件：

- `car_control_ros/line_follow_path_ros.py`
- `car_control_ros/line_follow_ros.py`，作为巡线备份文件保留，不作为当前推荐启动入口。
- `car_control_ros/behavior_fusion.py`
- `car_control_http/behavior_http.py`

### perception

负责视觉和传感器感知。

未来内容：

- YOLO 检测。
- ROS 图像订阅。
- 雷达 LaserScan 处理。
- path_points 提取。
- road_state 分析。

候选迁移文件：

- `car_control_ros/vision_yolo_ros.py`
- `car_control_http/vision_yolo_http.py`
- 从 `line_follow_path_ros.py` 中拆出的 ROI、mask、path_points、road_state 逻辑。

暂时保留在根目录的调试脚本：

- `camera_ros.py`：相机调试保留脚本，不删除、不移动、不作为当前推荐入口。
- `lidar_ros.py`：雷达调试保留脚本，不删除、不移动、不作为当前推荐入口。

### skills

负责机器人能力接口。

未来内容：

- 运动 skill。
- LED skill。
- 视觉 skill。
- 状态查询 skill。
- Skill 到 Backend 的统一调度。

候选迁移文件：

- `car_control_agent/robot_skill_api.py`
- `car_control_agent/robot_memory.py`
- `car_control_agent/vision_context.py`

### agent

负责 AI Agent 和人机输入。

未来内容：

- HTTP Agent 入口。
- ROS Agent 入口。
- LLM 调用。
- 本地规则解析。
- 语音输入。
- prompt 模板。

候选迁移文件：

- `car_control_agent/main_agent_http.py`
- `car_control_agent/main_agent_ros.py`
- `car_control_agent/llm_command_parser.py`
- `car_control_agent/llm_api_client.py`
- `car_control_agent/voice_input.py`
- `car_control_agent/config_agent.py`
- `car_control_agent/agent_state.py`
- `car_control_agent/prompt_template.py`

### examples

负责示例程序和演示入口。

未来内容：

- 语音控制演示。
- HTTP Agent 演示。
- ROS Agent 演示。
- 巡线演示启动说明。

候选迁移文件：

- `car_control_agent/test.py`
- 后续新增的 demo 脚本。

### tests

负责测试和硬件验证脚本。

未来内容：

- ROS 控制方向测试。
- 摄像头测试。
- 雷达测试。
- Agent 解析测试。
- 语音输入测试。

候选迁移文件：

- `ros_control_test.py`
- `fusion_test.py`

暂时保留在根目录的调试脚本：

- `camera_ros.py`：相机调试保留脚本，不删除、不移动、不作为当前推荐入口。
- `lidar_ros.py`：雷达调试保留脚本，不删除、不移动、不作为当前推荐入口。

### archive

负责旧版本和历史备份。

未来内容：

- 已废弃入口。
- 历史稳定版本。
- 旧巡线版本。

候选迁移文件：

- `car_control_ros_stable_20260507/`
- `car_control_ros/line_follow_ros.py`：巡线备份文件，保留。
- 根目录旧版 `car_api.py`
- 根目录旧版 `control_adapter.py`
- 根目录旧版 `app.py`

暂时保留在根目录的历史实验入口：

- `main_fusion_ros.py`：历史视觉 / 雷达融合实验入口，不删除、不移动、不作为当前推荐入口。

### docs

负责文档。

未来内容：

- 项目结构说明。
- 启动命令。
- 当前功能状态。
- 模块迁移计划。
- 硬件连接说明。

## 现有文件未来迁移建议

```text
car_control_agent/main_agent_http.py        -> agent/
car_control_agent/main_agent_ros.py         -> agent/
car_control_agent/llm_command_parser.py     -> agent/
car_control_agent/llm_api_client.py         -> agent/
car_control_agent/voice_input.py            -> agent/

car_control_agent/robot_skill_api.py        -> skills/
car_control_agent/robot_memory.py           -> skills/
car_control_agent/vision_context.py         -> skills/

car_control_agent/backend_http.py           -> backend/
car_control_agent/backend_ros.py            -> backend/
car_control_http/car_api_http.py            -> backend/
car_control_ros/car_api_ros.py              -> backend/

car_control_ros/line_follow_path_ros.py     -> motion/
car_control_ros/behavior_fusion.py          -> motion/
car_control_http/behavior_http.py           -> motion/

car_control_ros/vision_yolo_ros.py          -> perception/
car_control_http/vision_yolo_http.py        -> perception/
camera_ros.py                               -> 保留在根目录（相机调试脚本，非当前推荐入口）
lidar_ros.py                                -> 保留在根目录（雷达调试脚本，非当前推荐入口）

car_control_agent/test.py                   -> examples/ or tests/
ros_control_test.py                         -> tests/
fusion_test.py                              -> tests/ or archive/

car_control_ros_stable_20260507/            -> archive/
car_control_ros/line_follow_ros.py          -> 保留为巡线备份文件，不移动
app.py                                      -> archive/ or examples/
car_api.py                                  -> archive/
control_adapter.py                          -> archive/
main_fusion_ros.py                          -> 保留在根目录（历史融合实验入口，非当前推荐入口）
```

## 第一阶段说明

第一阶段不迁移代码。

本阶段只做：

- 新建目标目录。
- 在每个目录下加入 `README.md`。
- 新建本结构规划文档。
- 保持当前所有可运行脚本路径不变。

这样可以在不破坏现有功能的前提下，先明确后续重构方向。

## 后续迁移顺序

### 1. motion_controller

优先从 `car_control_ros/line_follow_path_ros.py` 中拆出运动控制部分。

建议先新增：

```text
motion/motion_controller.py
```

迁移内容：

- continuous steering。
- START_ALIGN。
- PASS_CURVE。
- POST_CURVE_RECENTER。
- safety stop 辅助逻辑。

### 2. backend

迁移 HTTP / ROS 后端适配。

目标是让 Agent 和 Skill 不直接关心 HTTP 或 ROS 的具体实现。

### 3. skills

迁移 `RobotSkillAPI` 和机器人能力接口。

目标是让 Skill 层只表达能力，不承载硬件细节。

### 4. agent

迁移 Agent 入口、LLM、语音、本地规则。

目标是让 Agent 层只负责输入、解析和调度 Skill。

### 5. examples

最后整理示例和演示入口。

目标是让用户能清楚知道：

- 如何启动 HTTP Agent。
- 如何启动 ROS Agent。
- 如何启动巡线。
- 如何运行语音输入测试。
