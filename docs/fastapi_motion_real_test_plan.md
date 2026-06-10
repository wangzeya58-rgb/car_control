# FastAPI 运动入口实车验证计划

## 路径说明

本文档中的 `~/car_control` 和 `~/car_bag_ws` 是本项目测试环境示例路径，请按自己的项目目录和 ROS 工作空间修改。

## 1. 测试目标

验证迁移后的 FastAPI 运动入口在真实小车上的方向和自动停车是否正确。

验证链路：

```text
前端 / curl
↓
FastAPI /api/ros/move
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
↓
小车实际运动
↓
自动 stop
```

测试接口：

- `GET /api/ros/status`
- `POST /api/ros/stop`
- `POST /api/ros/move`

测试动作：

- `stop`
- `rotate_left`
- `rotate_right`
- `forward`
- `backward`

本测试只验证方向映射和自动 `stop`，不评价 `0.2s` 极短动作下的底盘平顺性。

## 2. 当前前置条件

- FastAPI 运动入口已迁移到 `MotionController`。
- mock 测试文件：`tests/test_app_motion_controller_mock.py`
- mock 测试已通过。
- 巡线阶段记录：`line_follow_stage_node_2026_06_05_speed_profile_v2` 为待确认 / 历史阶段记录，不作为最终冻结依据
- Agent 短动作实车方向验证节点：`agent_motion_real_direction_verified_2026_06_05`
- 本测试不运行 `line_follow_path_ros.py`。

## 3. 安全原则

- 每次只测试一个动作。
- 先测试 status 和 stop。
- 再测试原地左右转。
- 最后测试前进 / 后退。
- 小车周围必须留出安全空间。
- 手靠近 `Ctrl+C`。
- 不要使用 `tee` 管道记录日志。
- 需要日志时使用 `script`。
- 如果小车动作异常，立即 `Ctrl+C` 或发布 `/cmd_vel` 零速度。
- 测试过程中不运行巡线程序。
- 测试过程中不运行 Agent 实车测试脚本。
- 测试过程中不运行 `follow_target`。

## 4. 启动准备

只写命令，不执行。

终端 1：启动 `roscore`

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
roscore
```

终端 2：启动 ROS 底盘、摄像头、雷达 launch

```zsh
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
roslaunch ymtec_diffcar ymtec_diffcar.launch
```

该 launch 是小车 ROS 运行基础。当前 `app.py` 发布 `/cmd_vel_raw`，再由 `cmd_vel_remap.py` 转发到 `/cmd_vel`；底盘 launch 未启动时，控制链路不完整。

终端 3：启动 FastAPI

```zsh
cd ~/car_control
source /opt/ros/noetic/setup.zsh
source ~/car_bag_ws/devel/setup.zsh
uvicorn app:app --host 0.0.0.0 --port 8000
```

`app.py` 当前定义的是 FastAPI `app` 对象，推荐使用 `uvicorn app:app` 启动服务。

如果需要保存完整日志，使用 `script`：

```zsh
script -f ./fastapi_motion_real_test_$(date +%Y%m%d_%H%M%S).log -c "uvicorn app:app --host 0.0.0.0 --port 8000"
```

不要使用：

```zsh
uvicorn app:app --host 0.0.0.0 --port 8000 2>&1 | tee xxx.log
```

原因：

`tee` 管道可能影响 `Ctrl+C` 中断处理，实车测试中必须优先保证紧急停车可靠。

## 5. curl 测试命令

假设 FastAPI 地址为：

```text
http://127.0.0.1:8000
```

如果实际端口不同，按实际输出修改。

### 5.1 status

```zsh
curl http://127.0.0.1:8000/api/ros/status
```

期望：

返回服务状态、`ros_available`、`last_action`。

### 5.2 stop

```zsh
curl -X POST http://127.0.0.1:8000/api/ros/stop
```

期望：

小车保持停止。

### 5.3 rotate_left

```zsh
curl -X POST http://127.0.0.1:8000/api/ros/move \
  -H "Content-Type: application/json" \
  -d '{"action":"rotate_left"}'
```

期望：

小车短暂左转后自动 `stop`。

### 5.4 rotate_right

```zsh
curl -X POST http://127.0.0.1:8000/api/ros/move \
  -H "Content-Type: application/json" \
  -d '{"action":"rotate_right"}'
```

期望：

小车短暂右转后自动 `stop`。

### 5.5 forward

```zsh
curl -X POST http://127.0.0.1:8000/api/ros/move \
  -H "Content-Type: application/json" \
  -d '{"action":"forward"}'
```

期望：

小车短距离前进后自动 `stop`。

### 5.6 backward

```zsh
curl -X POST http://127.0.0.1:8000/api/ros/move \
  -H "Content-Type: application/json" \
  -d '{"action":"backward"}'
```

期望：

小车短距离后退后自动 `stop`。

## 6. 推荐测试顺序

1. `GET /api/ros/status`
2. `POST /api/ros/stop`
3. `rotate_left`
4. `rotate_right`
5. `forward`
6. `backward`

说明：

先验证 `stop`，再验证原地旋转，最后验证前进 / 后退。

## 7. 测试记录表

| 序号 | 接口/动作 | 期望行为 | 实际行为 | 是否自动 stop | 是否方向正确 | 是否异常 | 备注 |
|---|---|---|---|---|---|---|---|
| 1 | status | 返回状态 |  |  |  |  |  |
| 2 | stop | 保持停止 |  |  |  |  |  |
| 3 | rotate_left | 短暂左转后自动 stop |  |  |  |  |  |
| 4 | rotate_right | 短暂右转后自动 stop |  |  |  |  |  |
| 5 | forward | 短距离前进后自动 stop |  |  |  |  |  |
| 6 | backward | 短距离后退后自动 stop |  |  |  |  |  |

## 8. 通过标准

- status 正常返回。
- stop 能可靠停车。
- `rotate_left` / `rotate_right` 方向正确。
- `forward` / `backward` 方向正确。
- 每个 move 动作结束后自动 `stop`。
- FastAPI 接口路径和 action 名称保持兼容。
- 未出现持续运动不停止。
- 未影响当前巡线主文件和巡线阶段记录。

## 9. 未通过处理

如果方向错误：

- 不要同时改多个地方。
- 先查看 `app.py` 日志，确认上层发出的 `linear_x` / `angular_z`。
- 使用 `rostopic echo` 查看 `/cmd_vel_raw` 和 `/cmd_vel` 的实际内容。
- 使用 `rostopic info` 查看相关 topic 是否存在多个 publisher。
- 检查 launch 中是否存在 `cmd_vel_remap.py` 或其它 remap 节点。
- 只有在 topic 内容与预期方向明确不一致时，才允许修改 Adapter 映射。
- 低速短动作下的小车不动、偏转、左右轮响应不一致，不直接作为方向映射错误处理，应优先作为底盘执行层现象记录。
- 不要修改 `MotionController` 方向语义。
- 不要修改 `line_follow_path_ros.py`。

如果不自动 `stop`：

- 优先检查 `MotionController._run_timed_motion()` 是否被调用。
- 不要修改巡线程序。

如果接口不通：

- 先检查 `app.py` 是否启动。
- 再检查端口。
- 再检查路径是否仍为 `/api/ros/move` 和 `/api/ros/stop`。
- 不要先改运动逻辑。

## 10. 不改内容

本实车验证计划不修改：

- `app.py`
- `MotionController`
- `RobotSkillAPI`
- Backend
- `line_follow_path_ros.py`
- `follow_target`
- FastAPI 接口
- 巡线参数
- 速度参数

## 11. 后续

通过 FastAPI 运动入口实车验证后，再考虑：

- 是否记录 `fastapi_motion_real_direction_verified_2026_06_05`
- 是否清理 `app.py` 中旧注释
- 是否进一步整理 FastAPI 与 WebUI 的 Skill 接口
- 是否规划 `follow_target` 作为复杂 Skill

## FastAPI 实车 curl 验证记录：发布话题修正

以下为历史排查过程记录，不作为当前最终方向结论。

第一次实车 curl 验证曾判断原 `FastApiRosMotionBackend` 映射不适合当前 `ymtec_diffcar.launch` 控制链。

现象：

- `forward` / `backward` 不明显或不动。
- `rotate_left` / `rotate_right` 表现为前进 / 后退。
- `app.py` 日志显示 `rotate_left` / `rotate_right` 被发布为 `linear.x` 正负。

当时排查过交换 `linear_x` / `angular_z` 的 Adapter 映射，但该方向不作为当前建议。

判断：

当前 `ymtec_diffcar.launch` 底盘控制链实测更接近标准 ROS `cmd_vel`：

```text
linear.x   前进 / 后退
angular.z  左转 / 右转
```

随后曾测试标准直通映射：

```python
cmd_linear_x = linear_x
cmd_angular_z = angular_z
```

注意：

- 不修改 `MotionController` 方向语义。
- 不修改 `AgentMotionBackendAdapter`。
- 不修改 `line_follow_path_ros.py`。
- 不修改当前巡线主文件或待确认巡线阶段记录。
- 不修改 `follow_target`。
- 不修改前端 API 路径。
- 不修改 action 名称。

修正后的 mock 期望：

- `forward` → `/cmd_vel_raw` 标准语义 `(0.12, 0.0)`，随后 `stop`
- `backward` → `/cmd_vel_raw` 标准语义 `(-0.12, 0.0)`，随后 `stop`
- `rotate_left` → `/cmd_vel_raw` 标准语义 `(0.0, 0.03)`，随后 `stop`
- `rotate_right` → `/cmd_vel_raw` 标准语义 `(0.0, -0.03)`，随后 `stop`
- `stop` → `/cmd_vel_raw` 标准语义 `(0.0, 0.0)`

第二次实车 curl 验证发现：

- `forward` / `backward` 变成一次左转、一次右转。
- `rotate_left` / `rotate_right` 不动。

进一步只读检查确认 `ymtec_diffcar.launch` 中存在 `cmd_vel_remap.py`：

```text
/cmd_vel_raw
→ cmd_vel_remap.py
→ /cmd_vel
```

其中 `/cmd_vel_raw` 应接收标准 ROS `cmd_vel` 语义：

```text
linear.x   前进 / 后退
angular.z  左转 / 右转
```

`cmd_vel_remap.py` 再把标准语义转换成底盘设备 raw 语义并发布到 `/cmd_vel`。

最终结论：

- FastAPI 方向异常的最终原因不是 `MotionController` 语义错误，也不是简单符号问题。
- 原因是 `app.py` 直接发布 `/cmd_vel`，绕过了 `ymtec_diffcar.launch` 中的 `cmd_vel_remap.py`。
- `app.py` 应发布到 `/cmd_vel_raw`，不应直接发布 `/cmd_vel`。

正确链路：

```text
FastAPI
→ MotionController
→ publish /cmd_vel_raw
→ cmd_vel_remap.py
→ publish /cmd_vel
→ 底盘
```

## FastAPI 前后测试速度调整记录

`/cmd_vel_raw` 话题修正后，实车 curl 验证结果：

- `rotate_left` / `rotate_right` 方向准确。
- `forward` / `backward` 不动或不明显。

判断：

- 这不是方向映射错误。
- 更可能是 `FORWARD_SPEED = 0.05` 对 TT 电机 / 底盘执行层前后运动太低。
- `0.2s` 极短动作下，低于启动阈值时前进 / 后退不容易观察。

本次调整：

```python
FORWARD_SPEED = 0.12
TURN_SPEED = 0.03
MOVE_DURATION = 2.0
```

其中 `TURN_SPEED = 0.03` 暂不修改，因为左右方向已经准确。

调整后的 mock 期望：

- `forward` → raw `(0.12, 0.0)`，随后 `stop`
- `backward` → raw `(-0.12, 0.0)`，随后 `stop`
- `rotate_left` → raw `(0.0, 0.03)`，随后 `stop`
- `rotate_right` → raw `(0.0, -0.03)`，随后 `stop`
- `stop` → raw `(0.0, 0.0)`

## MotionController timed motion 持续发布记录

FastAPI 实车测试中，将 `MOVE_DURATION` 调到 `2.0s` 后观察到：

- 程序运行时间确实变长。
- 电机没有持续运动同样时长。

原因：

- `cmd_vel_remap.py` 中存在 `0.5s` 超时自动停车保护。
- 旧 `MotionController._run_timed_motion()` 逻辑是：
  - 发布一次运动命令
  - `sleep(duration)`
  - 发布 `stop`
- 当 duration 较长时，`cmd_vel_remap.py` 会在 `0.5s` 内没有收到新速度命令后提前自动停车。

本次统一运动控制层修正：

- `MotionController._run_timed_motion()` 改为在 duration 内持续发布速度命令。
- 持续发布间隔为 `0.1s`，约 `10Hz`。
- 动作结束后仍发布 `stop`。

该修改同时影响：

- Agent 短动作。
- FastAPI 短动作。

不涉及：

- 方向映射。
- `/cmd_vel_raw` 发布话题。
- `FastApiRosMotionBackend` 映射。
- 巡线。
- `follow_target()`。

## FastAPI 运动入口当前冻结状态

当前 FastAPI 运动链路状态、发布 topic、Adapter 映射、速度参数和后续排查规则已冻结记录在：

```text
docs/fastapi_motion_current_status.md
```

后续继续实车验证时，应先参考该文档。低速短动作下的“不动、偏转、左右轮响应不一致”不应直接判定为方向映射错误；必须先通过 `rostopic echo` / `rostopic info` 确认 topic 内容和 publisher 链路。
