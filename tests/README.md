# tests

未来用于放置测试脚本。

目标职责：
- 摄像头测试。
- 雷达测试。
- ROS 底盘方向映射测试。
- Agent 命令解析测试。
- 语音输入测试。
- Agent / MotionController mock 调用链测试。

后续可迁移 `camera_ros.py`、`lidar_ros.py`、`ros_control_test.py`、`fusion_test.py` 等历史测试/实验脚本；这些脚本不作为当前推荐入口。

当前阶段只做目录准备，不迁移现有代码。

## Agent 短动作 mock 测试

测试文件：

```text
tests/test_robot_skill_motion_mock.py
```

用途：

验证 `RobotSkillAPI` 到 `MotionController` 的短动作调用链，不连接 ROS / HTTP。

覆盖动作：

- `RobotSkillAPI.stop_robot()`
- `RobotSkillAPI.move_forward_short()`
- `RobotSkillAPI.move_backward_short()`
- `RobotSkillAPI.turn_left_short()`
- `RobotSkillAPI.turn_right_short()`
- `RobotSkillAPI.search_target()`

运行命令：

```zsh
python3 tests/test_robot_skill_motion_mock.py
```

注意：

该测试是 mock / dry-run 测试，不会启动小车，不会发布 `cmd_vel`。

## FastAPI 运动入口 mock 测试

测试文件：

```text
tests/test_app_motion_controller_mock.py
```

用途：

验证 FastAPI action 经过 `MotionController` 后是否生成当前 `/cmd_vel_raw` 标准 ROS 语义命令。

覆盖动作：

- `forward`
- `backward`
- `rotate_left`
- `rotate_right`
- `stop`

当前测试已适配 `MotionController._run_timed_motion()` 持续发布逻辑，不再要求只发布一次速度；只检查动作命令是否出现，以及最后是否 `stop`。

运行命令：

```zsh
python3 tests/test_app_motion_controller_mock.py
```

注意：

该测试不会启动 FastAPI，不会启动 ROS，不会发布真实 `cmd_vel`。

## Agent 短动作实车手动入口

测试文件：

```text
tests/agent_motion_real_test_manual.py
```

用途：

用于低速、短时、单动作实车验证 Agent 短动作链路。

安全边界：

- 默认 dry-run，不初始化真实 ROS / HTTP backend。
- 只有显式传入 `--execute` 才会真实执行。
- 每次只执行一个动作。

支持动作：

- `stop`
- `turn_left`
- `turn_right`
- `forward`
- `backward`
- `search`

示例 dry-run：

```zsh
python3 tests/agent_motion_real_test_manual.py --backend ros --action stop --dry-run
```

## 待确认 / legacy 测试

### `tests/test_motion_controller.py`

状态：待更新 / legacy。

原因：

- 该文件仍可能反映 `MotionController` 早期“一次发布 + stop”的逻辑。
- 当前 `MotionController._run_timed_motion()` 已改为 duration 内持续发布。
- 当前 `MotionController` 使用封装层语义：
  - `linear_x > 0` 前进
  - `linear_x < 0` 后退
  - `angular_z > 0` 左转
  - `angular_z < 0` 右转
- 该文件中的 `test_move_forward()` 仍断言旧命令形态，不建议作为当前有效验证入口。

后续处理建议：

- 要么更新为持续发布模型；
- 要么归档为早期 MotionController 实验测试。

### `tests/test_ros_backend.py`

状态：待确认。

用途：

- 当前只验证 `RosBackend` 没有 publisher 时的 dry-run / safety 行为。
- 不连接真实 ROS。
- 不发布真实 `cmd_vel`。

是否保留为正式 backend 测试，后续待确认。
