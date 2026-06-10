# Agent Motion Integration Status

本文记录当前 Agent / RobotSkillAPI 接入 MotionController 的进度，作为后续 MovementSkill 和统一运动控制层整理的基线。

## 当前已完成

- `RobotSkillAPI` 已创建 `self.motion_controller`。
- `backend="http"` 时，`MotionController` 通过 `AgentMotionBackendAdapter` 绑定 `self.http_backend`。
- `backend="ros"` 时，`MotionController` 通过 `AgentMotionBackendAdapter` 绑定 `self.ros_backend`。
- `stop_robot()` 已从直接调用 `backend.stop()` 改为调用 `motion_controller.stop()`。
- `RobotSkillAPI.move_forward_short()` 已从直接调用 `http_backend.move_forward_short()` / `ros_backend.move_forward_short()`，改为调用 `motion_controller.move_forward(duration)`。
- `RobotSkillAPI.move_backward_short()` 已新增，并接入 `motion_controller.move_backward(duration)`。
- `RobotSkillAPI.turn_left_short()` 已从直接调用 `http_backend.turn_left_short()` / `ros_backend.turn_left_short()`，改为调用 `motion_controller.turn_left(duration)`。
- `RobotSkillAPI.turn_right_short()` 已从直接调用 `http_backend.turn_right_short()` / `ros_backend.turn_right_short()`，改为调用 `motion_controller.turn_right(duration)`。
- `RobotSkillAPI.search_target()` 中的短时间搜索旋转动作已从直接调用 `http_backend.search_motion()` / `ros_backend.search_motion()`，改为调用 `motion_controller.search_rotate(duration=SEARCH_DURATION)`。
- `MotionController.search_rotate()` 已新增，用于目标搜索时的原地右转搜索动作，并通过 `_run_timed_motion()` 自动执行结束停车。
- `MotionController.move_forward()` 当前使用封装层方向映射：
  - 前进：`linear_x = abs(speed)`
  - `angular_z = 0.0`
- `MotionController.move_backward()` 当前使用封装层方向映射：
  - 后退：`linear_x = -abs(speed)`
  - `angular_z = 0.0`
- `MotionController.turn_left()` 当前使用封装层方向映射：
  - `linear_x = 0.0`
  - 左转：`angular_z = abs(speed)`
- `MotionController.turn_right()` 当前使用封装层方向映射：
  - `linear_x = 0.0`
  - 右转：`angular_z = -abs(speed)`
- `move_backward_short()` 当前只是 `RobotSkillAPI` 层接口，Agent parser / 自然语言入口尚未接入。
- 因旧 `backend_http.py` / `backend_ros.py` 没有 `publish_cmd()`，当前在 `robot_skill_api.py` 中新增 `AgentMotionBackendAdapter`，临时为 `MotionController` 提供 `publish_cmd()` / `stop()` 接口。
- `AgentMotionBackendAdapter` 的 HTTP 分支直接调用 `send_control(linear_x, angular_z)`。
- `AgentMotionBackendAdapter` 的 ROS 分支通过 `publish_cmd(self.backend.cmd_pub, -angular_z, -linear_x)` 适配旧 ROS raw `cmd_vel` 映射。

## 当前调用链

### stop_robot()

修改前：

```text
RobotSkillAPI.stop_robot()
↓
http_backend.stop() / ros_backend.stop()
```

修改后：

```text
RobotSkillAPI.stop_robot()
↓
motion_controller.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

### move_forward_short()

修改前：

```text
RobotSkillAPI.move_forward_short()
↓
http_backend.move_forward_short() / ros_backend.move_forward_short()
```

修改后：

```text
RobotSkillAPI.move_forward_short()
↓
MotionController.move_forward(duration)
↓
MotionController._run_timed_motion()
↓
AgentMotionBackendAdapter.publish_cmd()
↓
MotionController.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

### move_backward_short()

修改前：

```text
RobotSkillAPI 中尚未实现 move_backward_short()
```

修改后：

```text
RobotSkillAPI.move_backward_short()
↓
MotionController.move_backward(duration)
↓
MotionController._run_timed_motion()
↓
AgentMotionBackendAdapter.publish_cmd()
↓
MotionController.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

### turn_left_short()

修改前：

```text
RobotSkillAPI.turn_left_short()
↓
http_backend.turn_left_short() / ros_backend.turn_left_short()
```

修改后：

```text
RobotSkillAPI.turn_left_short()
↓
MotionController.turn_left(duration)
↓
MotionController._run_timed_motion()
↓
AgentMotionBackendAdapter.publish_cmd()
↓
MotionController.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

### turn_right_short()

修改前：

```text
RobotSkillAPI.turn_right_short()
↓
http_backend.turn_right_short() / ros_backend.turn_right_short()
```

修改后：

```text
RobotSkillAPI.turn_right_short()
↓
MotionController.turn_right(duration)
↓
MotionController._run_timed_motion()
↓
AgentMotionBackendAdapter.publish_cmd()
↓
MotionController.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

### search_target()

修改前：

```text
RobotSkillAPI.search_target()
↓
http_backend.search_motion() / ros_backend.search_motion()
↓
旧 backend rotate_search()
↓
旧 backend.stop()
```

修改后：

```text
RobotSkillAPI.search_target()
↓
MotionController.search_rotate(duration=SEARCH_DURATION)
↓
MotionController._run_timed_motion()
↓
AgentMotionBackendAdapter.publish_cmd()
↓
MotionController.stop()
↓
AgentMotionBackendAdapter.stop()
↓
旧 backend.stop()
```

## 关键函数解释

### stop_robot()

- Agent 层停车技能。
- 用户语音或文本触发停车时调用。
- 当前负责更新 `current_mode`、`last_command`、`RobotMemory`，并返回 Agent 统一结果格式。

### MotionController.stop()

- 统一运动控制层停车接口。
- 会先 `reset_steering_smoothing()`。
- 再调用 `backend.stop()`。

### backend.stop()

- 底层通信层停车命令。
- ROS 后端发送 `/cmd_vel` 零速度。
- HTTP 后端调用小车 HTTP 停车接口。

### move_backward_short()

- Agent 层短时间后退技能接口。
- 当前已经接入 `MotionController`。
- 但还没有接入自然语言 parser，所以用户语音或文本不一定能直接触发。

### MotionController.move_backward()

- 统一运动控制层后退接口。
- 使用封装层语义 `linear_x < 0` 表示后退。
- 通过 `_run_timed_motion()` 执行短时间后退并自动 `stop()`。

### MotionController.search_rotate()

- 统一运动控制层搜索旋转接口。
- 用于 `search_target()` 的短时间原地旋转搜索动作。
- 当前方向保持旧 `backend.search_motion()` 的右转搜索行为。
- 如果未传入 `speed`，使用 `default_search_turn_speed`。
- 通过 `_run_timed_motion()` 执行短时间旋转并自动 `stop()`。

## Agent 短动作 mock 验证记录

节点名称：

```text
agent_motion_mock_verified_2026_06_05
```

测试文件：

```text
tests/test_robot_skill_motion_mock.py
```

覆盖动作：

- `RobotSkillAPI.stop_robot()`
- `RobotSkillAPI.move_forward_short()`
- `RobotSkillAPI.move_backward_short()`
- `RobotSkillAPI.turn_left_short()`
- `RobotSkillAPI.turn_right_short()`
- `RobotSkillAPI.search_target()`

`MockBackend` 行为：

- `MockBackend.commands` 记录 `publish_cmd(linear_x, angular_z)`。
- `MockBackend.stop_count` 记录 `stop()` 调用次数。
- 测试在导入 `RobotSkillAPI` 前 stub 掉 `backend_http` / `backend_ros`，避免连接真实 ROS / HTTP。

验证命令：

```zsh
python3 -m py_compile motion/motion_controller.py car_control_agent/robot_skill_api.py tests/test_robot_skill_motion_mock.py
python3 tests/test_robot_skill_motion_mock.py
```

测试结果：

- `py_compile` 通过。
- `tests/test_robot_skill_motion_mock.py` 通过。
- 未连接真实 ROS / HTTP。
- 未发布真实 `cmd_vel`。

结论：

Agent 短动作已经通过 mock 后端验证，可以确认 `RobotSkillAPI → MotionController → Backend Adapter` 的基本调用链可用。

## Agent 短动作实车方向验证记录

节点名称：

```text
agent_motion_real_direction_verified_2026_06_05
```

通过内容：

- mock 验证已完成。
- 实车方向验证已完成。
- `stop` / `forward` / `backward` / `left` / `right` / `search` 方向映射正确。
- 每个短动作结束后自动 `stop` 正常。
- `0.2s` 极短动作下的轮子响应差异属于底盘低速瞬态现象，不作为 Agent / MotionController 映射失败。
- `search_target(target_class="person")` 中的 `person` 只是默认目标类别，本次只验证搜索旋转方向和自动 `stop`，不验证视觉识别。
- `follow_target()` 仍暂不迁移。
- `line_follow_path_ros.py` 仍作为巡线稳定基线，不参与本次验证。

## FastAPI 运动入口迁移记录

`app.py` / FastAPI 运动入口已迁移到 `MotionController`。

保留的 API 路径：

- `/api/ros/status`
- `/api/ros/move`
- `/api/ros/stop`

保留的 action 名称：

- `forward`
- `backward`
- `rotate_left`
- `rotate_right`
- `stop`

迁移后调用链：

```text
/api/ros/move
↓
do_move(action)
↓
MotionController
↓
FastApiRosMotionBackend
↓
publish /cmd_vel_raw
↓
cmd_vel_remap.py
↓
/cmd_vel
```

`app.py` 内部不再由业务层直接构造 `Twist`，而是通过 `MotionController` 统一运动语义，再由 `FastApiRosMotionBackend` 发布标准 ROS `cmd_vel` 语义到 `/cmd_vel_raw`。

FastAPI 第一次实车 curl 验证发现旧交换映射不适合当前 `ymtec_diffcar.launch` 控制链：

- `forward` / `backward` 不明显或不动。
- `rotate_left` / `rotate_right` 表现为前进 / 后退。
- `app.py` 日志显示 `rotate_left` / `rotate_right` 被发布为 `linear.x` 正负。

`FastApiRosMotionBackend` 已改为标准 ROS `cmd_vel` 映射：

```python
cmd_linear_x = linear_x
cmd_angular_z = angular_z
```

修正后 `/cmd_vel_raw` 标准 ROS 语义：

- `forward` → `linear.x = 0.12`
- `backward` → `linear.x = -0.12`
- `rotate_left` → `angular.z = 0.03`
- `rotate_right` → `angular.z = -0.03`

第二次实车 curl 验证确认最终问题是发布话题层级：

- `app.py` 直接发布 `/cmd_vel`，绕过了 `ymtec_diffcar.launch` 中的 `cmd_vel_remap.py`。
- `/cmd_vel_raw` 应接收标准 ROS `cmd_vel` 语义。
- `/cmd_vel` 是底盘设备 raw 控制入口，由 `cmd_vel_remap.py` 发布。

最终正确链路：

```text
FastAPI
→ MotionController
→ publish /cmd_vel_raw
→ cmd_vel_remap.py
→ publish /cmd_vel
→ 底盘
```

`app.py` 仍保留底层 `publish_cmd()`，现在用于发布 `/cmd_vel_raw`。

`/cmd_vel_raw` 话题修正后，实车 curl 验证显示 `rotate_left` / `rotate_right` 方向准确，但 `forward` / `backward` 不动或不明显。判断前后不明显不是方向映射错误，而是 `FORWARD_SPEED = 0.05` 对底盘前后运动太低。

FastAPI 前后测试速度已调整：

- `FORWARD_SPEED = 0.12`
- `TURN_SPEED = 0.03` 保持不变
- `MOVE_DURATION = 0.2` 保持不变

## MotionController timed motion 持续发布记录

`MotionController._run_timed_motion()` 已从“一次发布 + sleep(duration) + stop”改为“duration 内持续发布 + stop”。

修改原因：

- `ymtec_diffcar.launch` 中的 `cmd_vel_remap.py` 有 `0.5s` 超时自动停车保护。
- 旧逻辑只在动作开始时发布一次速度命令。
- 当 `duration` 较长时，`cmd_vel_remap.py` 会因为 `0.5s` 内没有收到新速度命令而提前停车。
- MotionController 仍继续 sleep，导致程序运行时间变长，但电机没有持续运动对应时长。

当前策略：

- 在 `duration` 内按 `0.1s` 间隔重复发布速度命令。
- 发布频率约 `10Hz`。
- 动作结束后仍调用 `stop()`。
- 发生异常时仍尽量进入 `finally` 调用 `stop()`。

影响范围：

- Agent 短动作受益。
- FastAPI 短动作受益。
- 不涉及方向映射。
- 不涉及巡线。
- 不涉及 `follow_target()`。

mock 测试文件：

```text
tests/test_app_motion_controller_mock.py
```

实车验证计划：

```text
docs/fastapi_motion_real_test_plan.md
```

本迁移不涉及 `line_follow_path_ros.py`，不涉及 `follow_target()`。

## 当前未迁移的运动 Skill

- `follow_target()`

## 当前不建议立即迁移

- `follow_target()`

原因：

- `follow_target()` 不是简单短动作。
- 后续需要结合视觉、目标丢失、安全距离、循环控制等逻辑。
- 过早迁移会把感知状态机和运动控制层混在一起。

## 下一步建议

- 不要立即迁移 `follow_target()`。
- 下一步建议先做低速、短时间实车验证：
  - `move_forward_short()`
  - `move_backward_short()`
  - `turn_left_short()`
  - `turn_right_short()`
- `search_target()` 已完成搜索旋转短动作迁移，后续只验证调用链和方向，不要继续扩展视觉搜索状态机。
- 实车验证完成后，下一步不建议直接迁移 `follow_target()`。
- 可以先考虑整理独立 `MovementSkill`，或者单独检查 Agent parser / 自然语言入口如何调用这些短动作。
- `follow_target()` 涉及视觉、目标丢失、安全距离、循环控制，不应和简单短动作一起迁移。

## 风险记录

- ROS 和 HTTP 的方向映射不一样。
- `MotionController.move_forward()` 已切换为封装层语义。
- `MotionController.move_backward()` 已切换为封装层语义。
- `MotionController.turn_left()` / `MotionController.turn_right()` 已切换为封装层语义。
- 目前前进、后退、左转、右转动作通过 `AgentMotionBackendAdapter` 兼容 HTTP 和 ROS。
- `move_backward_short()` 已经接入 `MotionController`，但 Agent parser 尚未接入，自然语言可能还不能直接触发。
- 后退方向已经通过 dry-run 验证为：
  - 封装层 `linear_x < 0`
  - ROS raw `angular.z > 0`
- 后退仍建议实车低速、短时间确认。
- 左右转方向已完成代码推导和 dry-run 验证，但仍建议实车低速、短时间确认。
- `AgentMotionBackendAdapter` 当前放在 `robot_skill_api.py` 中，是为了最小改动，后续结构稳定后可再考虑独立文件，但当前不要重构。
- `search_target()` 只完成短时间搜索旋转迁移，旧 backend 中的 `search_motion()` 暂时保留，避免破坏其它入口。
- 不要因为补齐 `move_backward_short()` 和 `search_rotate()` 就立即迁移 `follow_target()`。
- 不要直接迁移所有动作。
- 不要修改巡线、YOLO、雷达融合、ROS backend、HTTP backend。

## 当前暂停点

当前已完成：

```text
stop_robot() -> MotionController.stop()
move_forward_short() -> MotionController.move_forward()
move_backward_short() -> MotionController.move_backward()
turn_left_short() -> MotionController.turn_left()
turn_right_short() -> MotionController.turn_right()
search_target() -> MotionController.search_rotate()
```

后续继续时，Agent 短动作方向映射已完成实车验证；如需继续优化 `0.2s` 极短动作下的低速平顺性，应作为底盘硬件 / 固件执行层限制单独记录，不要同时迁移 `follow_target()`。当前工程范围不包含 STM32 源码、底层 PID、PWM 死区补偿、编码器闭环或固件协议修改。

## FastAPI 运动入口当前冻结状态

FastAPI 运动入口的当前状态已记录在：

```text
docs/fastapi_motion_current_status.md
```

当前结论：

- FastAPI 入口已迁移到 `MotionController`。
- 当前发布 topic 和 Adapter 映射以 `app.py` 当前代码为准。
- 低速短脉冲下的小车不动、偏转、左右轮响应不一致，不再直接作为方向映射错误处理。
- 后续涉及方向问题时，必须先检查控制日志、`rostopic echo`、`rostopic info` 和 remap 节点，再决定是否修改 Adapter。
