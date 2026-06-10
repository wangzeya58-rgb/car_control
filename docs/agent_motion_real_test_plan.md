# Agent 短动作低速实车验证计划

## 路径说明

本文档中的 `~/car_control` 和 `~/car_bag_ws` 是本项目测试环境示例路径，请按自己的项目目录和 ROS 工作空间修改。

## 1. 测试目标

验证以下调用链在真实小车上是否可用：

```text
Agent / RobotSkillAPI
↓
MotionController
↓
Backend
↓
ROS / HTTP
↓
小车实际运动
↓
自动 stop
```

测试对象：

- `stop_robot()`
- `move_forward_short()`
- `move_backward_short()`
- `turn_left_short()`
- `turn_right_short()`
- `search_target()`

本测试不是巡线测试，不运行 `line_follow_path_ros.py`。
本测试只验证 Agent 短动作是否能正确执行并自动停车。

## 2. 当前前置条件

- mock 验证节点：`agent_motion_mock_verified_2026_06_05`
- mock 测试文件：`tests/test_robot_skill_motion_mock.py`
- mock 测试已通过
- 巡线阶段记录：`line_follow_stage_node_2026_06_05_speed_profile_v2` 为待确认 / 历史阶段记录，不作为最终冻结依据
- 当前巡线主文件 `line_follow_path_ros.py` 本次不参与测试

## 3. 安全原则

- 每次只测试一个动作。
- 每个动作持续时间必须很短。
- 测试前确保小车四周有安全距离。
- 首先测试 `stop_robot()`。
- 前进 / 后退测试时，手必须靠近 `Ctrl+C`。
- 不要使用 `tee` 管道记录日志。
- 需要日志时使用 `script`。
- 如果小车动作异常，立即 `Ctrl+C` 或发布 `/cmd_vel` 零速度。
- 测试过程中不运行巡线程序。
- 测试过程中不运行 `follow_target`。
- 测试过程中不运行 YOLO / 雷达融合控制程序。

## 4. 推荐测试顺序

推荐使用单动作测试入口：

```text
tests/agent_motion_real_test_manual.py
```

该脚本默认 dry-run，只有显式传入 `--execute` 才会执行真实动作。

dry-run 示例：

```zsh
python3 tests/agent_motion_real_test_manual.py --backend ros --action stop --dry-run
```

真实执行示例，只写入计划，不要在准备阶段运行：

```zsh
python3 tests/agent_motion_real_test_manual.py --backend ros --action turn_left --duration 0.2 --execute
```

建议测试顺序：

1. `stop`
2. `turn_left`
3. `turn_right`
4. `forward`
5. `backward`
6. `search`

### 第 1 步：stop_robot()

目的：

确认 Agent 能通过 `MotionController` 调用真实 backend 停车。

观察：

- 小车应保持停止。
- 日志应显示 `stop_robot` 调用。
- 不应出现异常。

### 第 2 步：turn_left_short()

目的：

优先用原地小角度旋转验证运动方向，因为原地旋转比前进更安全。

观察：

- 小车应短暂左转后自动停止。
- 若方向反了，记录为方向映射问题，不继续测试其它运动。

### 第 3 步：turn_right_short()

观察：

- 小车应短暂右转后自动停止。
- 左右方向应与命令一致。

### 第 4 步：move_forward_short()

观察：

- 小车应短距离前进后自动停止。
- 若前进方向反了，立即停止并记录。

### 第 5 步：move_backward_short()

观察：

- 小车应短距离后退后自动停止。

### 第 6 步：search_target()

观察：

- 小车应按当前定义做短时间右转搜索。
- 动作结束后自动 `stop`。
- 如果方向与旧 `search_motion` 不一致，记录问题，不继续扩展视觉搜索。

## 5. ROS 后端测试准备

需要先启动 ROS 环境。

计划命令：

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
cd ~/car_control
```

然后再启动 `main_agent_ros.py` 或项目当前 ROS Agent 入口。

当前只读确认到 ROS Agent 文件：

```text
car_control_agent/main_agent_ros.py
```

脚本式入口建议命令：

```zsh
python3 car_control_agent/main_agent_ros.py
```

模块方式是否可用待实测确认：

```zsh
python3 -m car_control_agent.main_agent_ros
```

## 6. HTTP 后端测试准备

如果使用 HTTP 后端，需要确认 ESP32 / 小车 HTTP 控制服务已启动，并且 `/control` 或 `/move` 接口可访问。

当前只读确认到 HTTP Agent 文件：

```text
car_control_agent/main_agent_http.py
```

脚本式入口建议命令：

```zsh
python3 car_control_agent/main_agent_http.py
```

模块方式是否可用待实测确认：

```zsh
python3 -m car_control_agent.main_agent_http
```

不要在文档中写死不确定 IP。

## 7. 日志记录方式

普通测试：

直接运行 Agent 入口，不使用 `tee`。

需要保存完整日志时：

```zsh
script -f ./agent_motion_real_test_$(date +%Y%m%d_%H%M%S).log -c "待测试命令"
```

不要使用：

```zsh
python3 xxx.py 2>&1 | tee xxx.log
```

原因：

`tee` 管道可能影响 `Ctrl+C` 对 Python / ROS 程序的中断处理，实车测试中必须优先保证紧急停车可靠。

## 8. 测试记录表

| 序号 | 动作 | 后端 | 期望行为 | 实际行为 | 是否自动 stop | 是否方向正确 | 是否异常 | 备注 |
|---|---|---|---|---|---|---|---|---|
| 1 | `stop_robot` |  | 保持停止 |  |  |  |  |  |
| 2 | `turn_left_short` |  | 短暂左转后自动停止 |  |  |  |  |  |
| 3 | `turn_right_short` |  | 短暂右转后自动停止 |  |  |  |  |  |
| 4 | `move_forward_short` |  | 短距离前进后自动停止 |  |  |  |  |  |
| 5 | `move_backward_short` |  | 短距离后退后自动停止 |  |  |  |  |  |
| 6 | `search_target` |  | 短时间右转搜索后自动停止 |  |  |  |  |  |

## 9. 通过标准

- 每个动作都能执行。
- 每个动作结束后自动 `stop`。
- `stop_robot` 能可靠停车。
- 左右转方向正确。
- 前进 / 后退方向正确。
- `search_target` 方向与当前定义一致。
- 没有持续运动不停止的问题。
- 没有绕过 `MotionController` 的新入口。

## 10. 未通过时处理

如果方向错误：

- 不要立即改多个文件。
- 先确认是 `MotionController` 封装方向问题，还是 Backend raw 映射问题。
- 只改一个映射点。

如果不自动 `stop`：

- 优先检查 `MotionController._run_timed_motion()`。
- 不要修改巡线程序。

如果 ROS / HTTP 后端不一致：

- 记录差异。
- 不要同时改 ROS 和 HTTP 两套。

## 11. 不改内容

本实车验证计划不修改：

- `car_control_ros/line_follow_path_ros.py`
- `MotionController` 逻辑
- `RobotSkillAPI` 逻辑
- Backend 逻辑
- `app.py`
- FastAPI
- 巡线参数
- 速度参数

## 12. 下一步

通过该计划后，再考虑：

- 低速实车验证 Agent 短动作
- `app.py` / FastAPI 是否迁移到 `MotionController`
- `follow_target` 是否作为独立复杂 skill 重新设计

## 实车验证记录：方向映射验证通过

节点名称：

```text
agent_motion_real_direction_verified_2026_06_05
```

测试目标：

本次实车验证主要用于确认 Agent 短动作方向映射和自动 `stop` 是否正确，不用于评价低速短脉冲下的底盘平顺性。

测试对象：

- `stop`
- `turn_left`
- `turn_right`
- `forward`
- `backward`
- `search`

测试结论：

- 前进方向正确。
- 后退方向正确。
- 左转方向正确。
- 右转方向正确。
- `search` 旋转方向符合当前定义。
- 每个动作结束后能够自动 `stop`。
- `Agent → RobotSkillAPI → MotionController → Backend → 小车实际运动` 链路通过方向验证。

低速瞬态说明：

在 `0.2s` 极短动作测试中，前进和旋转第一次执行时出现左右轮响应速度不同，第二次动作正常。该现象更可能来自 TT 电机低速起步差异、减速箱间隙、静摩擦或底盘固件执行层起步补偿不足，不作为本次方向映射验证失败。当前工程范围不包含 STM32 源码、底层 PID、PWM 死区补偿、编码器闭环或固件协议修改。

`search` 说明：

`search` 动作当前调用 `search_target(target_class="person")`。其中 `person` 是默认目标类别，本次仅验证搜索旋转方向和自动 `stop`，不验证视觉识别或目标检测。
