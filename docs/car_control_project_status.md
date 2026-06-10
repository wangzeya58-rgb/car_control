# car_control 当前工程状态

## 路径说明

本文档中的 `~/car_control` 是项目目录示例路径；如果你的项目不在该目录，请替换为自己的项目路径。

本文档中的 `~/car_bag_ws` 是原始测试环境的 ROS 工作空间示例路径。新用户可以使用 `~/catkin_ws` 或自己的 catkin 工作空间路径。

## 外部依赖边界

当前 GitHub 仓库主要保存上层控制程序、Agent、MotionController、巡线程序、测试脚本和文档。

本仓库包含：

- `external_ros/ymtec_diffcar/`：当前实车测试使用的 ROS 底盘包最小副本。
- `external_ros/mini_laser_driver/`：当前完整 `ymtec_diffcar.launch` 默认依赖的雷达驱动包最小副本。

本仓库不包含：

- `yolov8n.pt` 模型权重
- STM32 / ESP32 底层固件源码
- Python 虚拟环境
- 历史日志、视频、bag、CSV

ROS 实车运行前，需要先把 `external_ros/ymtec_diffcar/` 和 `external_ros/mini_laser_driver/` 复制或软链接到 catkin 工作空间的 `src/` 下，再执行 `catkin_make` 并 source `devel/setup.zsh`。

当前完整 `ymtec_diffcar.launch` 默认 include `mini_laser_driver`。如果没有该包，完整 launch 会因为找不到 `mini_laser_driver` 而失败。

`yolov8n.pt` 不提交到 GitHub。用户需要按 README 说明自行下载并放置。

当前 FastAPI / ROS 控制链路依赖 `cmd_vel_remap.py` 将 `/cmd_vel_raw` 转换为底盘实际使用的 `/cmd_vel`。

## external_ros/ymtec_diffcar 和 external_ros/mini_laser_driver

当前仓库提供 `external_ros/ymtec_diffcar/` 作为底盘 ROS 包最小副本，并提供 `external_ros/mini_laser_driver/` 作为当前完整 launch 默认依赖的雷达驱动包最小副本。

这些目录不是 `car_control` 主 Python 代码的一部分。使用时需要复制或软链接到 catkin 工作空间的 `src/` 下，再编译和 source 环境。

`ymtec_diffcar.launch` 会启动：

- `usb_to_ros_node`
- `cmd_vel_remap.py`
- `cam_pub.py`
- `mini_laser_driver`

如果没有 `mini_laser_driver`，完整 launch 中的雷达 include 会失败。当前仓库已提供 `external_ros/mini_laser_driver/` 副本，应和 `ymtec_diffcar` 一起放入同一个 catkin 工作空间。若暂时不使用雷达，后续可新增 `no_lidar` launch，或临时手动注释掉雷达 include；本次不新增 `no_lidar` launch。

## 1. 当前巡线主文件与待确认阶段记录

```text
line_follow_stage_node_2026_06_05_speed_profile_v2
```

该节点名为历史阶段记录 / 待确认巡线节点名，不作为最终冻结依据。

当前可以确认的是：

- 当前巡线主文件 / 当前修改基线 / 当前推荐运行入口：`car_control_ros/line_follow_path_ros.py`
- 巡线备份文件：`car_control_ros/line_follow_ros.py`
- `car_control_ros/line_follow_ros.py` 保留，不作为当前推荐启动入口，也不归类为删除候选。

历史记录中的特点：

- 一圈约 1 分 30 秒。
- 当前速度参数曾记录为第二档最终候选。
- 正常路线中未出现 `path_jump_gate` / `stop_lost`。
- 过弯和回正现场观感较流畅。
- 末段 `straight_edge_guard_right` 由数据线识别和轮子被卡导致，不作为算法失稳。
- 第三档、第四档速度已测试，不作为稳定速度。
- 左右转不对称问题作为课堂实验保留项。

## 2. 当前巡线推荐启动命令

普通实车测试：

```zsh
cd ~/car_control
python3 -m car_control_ros.line_follow_path_ros
```

需要实时输出：

```zsh
cd ~/car_control
PYTHONUNBUFFERED=1 python3 -u -m car_control_ros.line_follow_path_ros
```

保存完整日志：

```zsh
cd ~/car_control
script -f ./line_follow_test_$(date +%Y%m%d_%H%M%S).log -c "PYTHONUNBUFFERED=1 python3 -u -m car_control_ros.line_follow_path_ros"
```

不要使用 `tee` 管道方式保存实车测试日志，因为可能影响 `Ctrl+C` 紧急停车。

## 3. 当前巡线主文件与备份文件

```text
car_control_ros/line_follow_path_ros.py
```

该文件当前作为巡线主文件 / 当前修改基线 / 当前推荐运行入口。除非明确要求，不要随意修改该文件中的巡线状态机、ROI、`path_points`、guard、recenter、`path_jump` 等核心逻辑。

备份文件：

```text
car_control_ros/line_follow_ros.py
```

该文件是巡线备份文件 / 历史保留版本，不作为当前推荐启动入口。不要删除、不要移动，也不要归类为无用文件。

## 4. 根目录保留的硬件调试 / 历史实验脚本

根目录仍保留以下脚本，作为硬件调试 / 历史实验参考，不属于当前主链路，也不作为当前推荐入口：

- `camera_ros.py`：硬件调试 / 相机测试保留脚本，用于单独测试 ROS 摄像头订阅、显示或图像链路。
- `lidar_ros.py`：硬件调试 / 雷达测试保留脚本，用于单独测试 `/scan` 雷达数据。
- `main_fusion_ros.py`：历史视觉 / 雷达融合实验入口，保留为旧融合实验参考。

当前推荐入口仍是：

- 巡线：`python3 -m car_control_ros.line_follow_path_ros`
- FastAPI：`uvicorn app:app --host 0.0.0.0 --port 8000`
- Agent ROS：`python3 -m car_control_agent.main_agent_ros`
- Agent HTTP：`python3 -m car_control_agent.main_agent_http`

后续如要重启融合能力，应重新设计为独立模块或 Agent Skill，不直接恢复为当前主入口。

## 5. 当前可继续开发的方向

### A. Agent / Skill / MotionController 集成

当前架构原则：

```text
Agent
↓
Skill
↓
MotionController
↓
Backend
↓
ROS / HTTP
```

约束：

- 所有运动能力最终统一到 `MotionController`。
- Backend 只负责通信，不负责运动逻辑。
- `RobotSkillAPI` 只负责编排，不直接控制运动。
- `line_follow_path_ros.py` 当前为巡线主文件，除非明确要求，不作为 Agent 集成的首选修改对象。

当前已统一到 `MotionController` 的能力：

```text
RobotSkillAPI.stop_robot()
→ MotionController.stop()
→ Backend.stop()

RobotSkillAPI.move_forward_short()
→ MotionController.move_forward()
→ Backend

RobotSkillAPI.move_backward_short()
→ MotionController.move_backward()
→ Backend

RobotSkillAPI.turn_left_short()
→ MotionController.turn_left()
→ Backend

RobotSkillAPI.turn_right_short()
→ MotionController.turn_right()
→ Backend

RobotSkillAPI.search_target()
→ MotionController.search_rotate()
→ Backend
→ stop()
```

`search_target()` 中的短时间旋转搜索动作已从旧 `backend.search_motion()` 迁移到 `MotionController.search_rotate()`。旧 backend 中的 `search_motion()` 暂时保留，用于兼容其它入口。

当前 mock 验证节点：

```text
agent_motion_mock_verified_2026_06_05
```

`tests/test_robot_skill_motion_mock.py` 已验证以下动作能通过 mock 后端完成调用链：

- `RobotSkillAPI.stop_robot()`
- `RobotSkillAPI.move_forward_short()`
- `RobotSkillAPI.move_backward_short()`
- `RobotSkillAPI.turn_left_short()`
- `RobotSkillAPI.turn_right_short()`
- `RobotSkillAPI.search_target()`

验证链路：

```text
RobotSkillAPI
→ MotionController
→ MockBackend.publish_cmd()
→ MockBackend.stop()
```

该测试在导入 `RobotSkillAPI` 前 stub 掉 `backend_http` / `backend_ros`，不连接真实 ROS / HTTP，不发布真实 `cmd_vel`。

下一步才考虑低速、短时间实车验证。`follow_target()` 暂不迁移。

低速实车验证计划见：

```text
docs/agent_motion_real_test_plan.md
```

Agent 短动作实车验证入口已准备：

```text
tests/agent_motion_real_test_manual.py
```

该脚本默认 dry-run，只有显式传入 `--execute` 才会执行真实动作。

当前 Agent 短动作已经完成三个阶段：

1. 代码迁移到 `MotionController`。
2. mock 后端验证通过。
3. 低速实车方向验证通过。

实车方向验证节点：

```text
agent_motion_real_direction_verified_2026_06_05
```

当前结论：

- Agent 短动作方向映射已验证。
- `stop` / `forward` / `backward` / `left` / `right` / `search` 方向正确。
- 每个短动作结束后能够自动 `stop`。
- `search_target(target_class="person")` 中的 `person` 只是默认目标类别，本阶段不验证视觉识别。
- 低速短动作的底盘响应不一致属于执行层瞬态现象。
- 后续如果要优化低速平顺性，应作为底盘硬件 / 固件执行层限制单独记录，不影响当前 Agent 调用链判断；当前工程范围不包含 STM32 源码、底层 PID、PWM 死区补偿、编码器闭环或固件协议修改。
- `follow_target()` 暂不迁移。

FastAPI 运动入口迁移状态：

- `app.py` / FastAPI 运动入口已迁移到 `MotionController`。
- 前端 API 路径保持不变：
  - `/api/ros/status`
  - `/api/ros/move`
  - `/api/ros/stop`
- action 名称保持不变：
  - `forward`
  - `backward`
  - `rotate_left`
  - `rotate_right`
  - `stop`
- `app.py` 内部不再由业务层直接构造 `Twist`，而是通过 `MotionController` 统一运动语义，再由 `FastApiRosMotionBackend` 发布标准 ROS `cmd_vel` 语义到 `/cmd_vel_raw`。
- FastAPI 第一次实车 curl 验证发现旧交换映射不适合当前 `ymtec_diffcar.launch` 控制链：
  - `forward` / `backward` 不明显或不动。
  - `rotate_left` / `rotate_right` 表现为前进 / 后退。
- `FastApiRosMotionBackend` 已改为标准 ROS `cmd_vel` 映射：
  - `cmd_linear_x = linear_x`
  - `cmd_angular_z = angular_z`
- 修正后 `/cmd_vel_raw` 标准 ROS 语义：
  - `forward` → `linear.x = 0.12`
  - `backward` → `linear.x = -0.12`
  - `rotate_left` → `angular.z = 0.03`
  - `rotate_right` → `angular.z = -0.03`
- 第二次实车 curl 验证确认最终问题是发布话题层级：`app.py` 直接发布 `/cmd_vel`，绕过了 `ymtec_diffcar.launch` 中的 `cmd_vel_remap.py`。
- 正确链路：
  - `FastAPI`
  - `MotionController`
  - publish `/cmd_vel_raw`
  - `cmd_vel_remap.py`
  - publish `/cmd_vel`
  - 底盘
- `/cmd_vel_raw`：标准 ROS `cmd_vel` 语义。
  - `linear.x` 前进 / 后退
  - `angular.z` 左转 / 右转
- `/cmd_vel`：底盘设备 raw 控制入口，由 `cmd_vel_remap.py` 发布。
- `app.py` 仍保留底层 `publish_cmd()`，现在用于发布 `/cmd_vel_raw`。
- `/cmd_vel_raw` 话题修正后，实车 curl 验证显示 `rotate_left` / `rotate_right` 方向准确，但 `forward` / `backward` 不动或不明显。
- 判断前后不明显不是方向映射错误，而是 `FORWARD_SPEED = 0.05` 对底盘前后运动太低。
- FastAPI 前后测试速度已调整：
  - `FORWARD_SPEED = 0.12`
  - `TURN_SPEED = 0.03` 保持不变
  - `MOVE_DURATION = 2.0`
- `MotionController._run_timed_motion()` 已从“一次发布 + sleep + stop”改为“duration 内持续发布 + stop”。
- 持续发布间隔为 `0.1s`，约 `10Hz`。
- 修改原因是 `cmd_vel_remap.py` 有 `0.5s` 超时自动停车保护；短动作期间需要持续刷新速度命令，避免被 watchdog 提前停车。
- 该修改同时影响 Agent 短动作和 FastAPI 短动作，是统一运动控制层改动。
- 该修改不涉及方向映射，不涉及巡线，不涉及 `follow_target()`。
- 本迁移不涉及 `line_follow_path_ros.py`，不涉及 `follow_target()`。
- mock 测试文件：`tests/test_app_motion_controller_mock.py`
- FastAPI 运动入口实车验证计划：`docs/fastapi_motion_real_test_plan.md`

### B. 学生课堂实验方向：左右转不对称

保留问题：

- 右转时线段基本保持在小车中心附近。
- 左转时更容易出现右轮压线行驶。

课堂实验目标：

让学生通过日志和视频分析左右转不对称原因，并尝试参数补偿。

可探索参数方向：

```text
LEFT_CURVE_TURN_SCALE
RIGHT_CURVE_TURN_SCALE
POST_CURVE_RECENTER_LEFT_TURN_SCALE
POST_CURVE_RECENTER_RIGHT_TURN_SCALE
```

对比指标：

- 线段是否更接近车体中心。
- `near_offset` / `mid_offset` / `far_offset` 是否更接近 0。
- 左转是否仍右轮压线。
- recenter 后是否减少 `straight_bias_guard_enter`。
- 是否引入 `path_jump_gate` / `stop_lost` 风险。

### C. 速度实验方向

当前最终候选速度为第二档：

```python
STEERING_BASE_FORWARD_SPEED = 0.58
STEERING_MIN_FORWARD_SPEED = 0.36
STRAIGHT_FORWARD_LOCK_FORWARD_SPEED = 0.58
CURVE_FORWARD_SPEED = 0.50
POST_CURVE_RECENTER_FORWARD_SCALE = 1.05
POST_CURVE_RECENTER_MIN_FORWARD_SPEED = 0.32
```

第三档和第四档不建议作为稳定速度：

- 第三档存在 `path_jump_gate` / `stop_lost` / `straight_edge_guard` 风险。
- 第四档弯道后 `post_curve_recenter` 无法可靠回正，`near/mid/far` 接近 ROI 边缘。

后续如要提速，应作为实验版本，不要覆盖当前待确认阶段记录。

## 5. Codex 后续修改原则

- 一次只改一个能力。
- 修改前先说明为什么做。
- 修改时明确改什么。
- 明确不改什么。
- 修改后必须说明风险。
- 修改后必须说明验证方式。
- 修改 Python 文件后必须执行 `py_compile`。
- 不允许大范围重构。
- 不允许同时修改巡线、Agent、Backend 多个层。
- `line_follow_path_ros.py` 当前为巡线主文件 / 当前修改基线，后续修改必须先明确目的。

## 6. 当前不建议继续修改的内容

- 不要继续叠加新的 guard。
- 不要继续随意修改 ROI / `path_points`。
- 不要继续提高全局速度。
- 不要继续修改 `path_jump_lost_latch`。
- 不要继续修改 `post_curve_recenter` 退出条件。
- 不要继续修改 `straight_forward_lock` weak_turn。

如需修改，必须作为新的实验分支，并记录与当前节点的对比。

## 7. FastAPI 运动入口当前冻结状态

当前 FastAPI 运动入口状态已单独冻结记录：

```text
docs/fastapi_motion_current_status.md
```

该文档记录当前发布 topic、Adapter 映射、速度参数、低速电机响应观察、之前误判原因和后续排查规则。后续不要仅凭低速短动作的实际车身表现继续修改 FastAPI 方向映射或 `/cmd_vel` / `/cmd_vel_raw` topic，必须先用 `rostopic echo` / `rostopic info` 取证。
