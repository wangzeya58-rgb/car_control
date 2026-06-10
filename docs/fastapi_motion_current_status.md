# FastAPI 运动入口当前状态

## 1. 当前定位

FastAPI 入口用于前端 / curl 控制小车短动作。

当前链路为：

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
ROS cmd_vel topic
↓
底盘执行
```

## 2. 当前已经完成的工作

- `app.py` 已迁移到 `MotionController`。
- FastAPI API 路径保持不变：
  - `GET /api/ros/status`
  - `POST /api/ros/stop`
  - `POST /api/ros/move`
- action 名称保持不变：
  - `forward`
  - `backward`
  - `rotate_left`
  - `rotate_right`
  - `stop`
- `tests/test_app_motion_controller_mock.py` 已更新并通过。
- `MotionController._run_timed_motion()` 已改为持续发布。
- 持续发布间隔为 `0.1s`，约 `10Hz`。
- 修改原因是 launch 中存在超时自动停车保护，单次发布会被 watchdog 提前 stop。

## 3. 当前速度参数

当前 `app.py` 中 FastAPI 短动作参数为：

```python
FORWARD_SPEED = 0.12
TURN_SPEED = 0.03
MOVE_DURATION = 2.0
```

## 4. 当前发布 topic 和 Adapter 映射

当前 `app.py` 发布 topic 为：

```text
/cmd_vel_raw
```

`FastApiRosMotionBackend` 当前使用标准直通映射：

```python
cmd_linear_x = linear_x
cmd_angular_z = angular_z
```

`MotionController` 输出的封装语义保持为：

```text
linear_x > 0   前进
linear_x < 0   后退
angular_z > 0  左转
angular_z < 0  右转
```

当前链路中，`/cmd_vel_raw` 使用标准 ROS cmd_vel 语义。`ymtec_diffcar.launch` 中的 `cmd_vel_remap.py` 再把 `/cmd_vel_raw` 转换为 `/cmd_vel`。

## 5. 本轮实车验证观察

- 四个方向都已经测试过。
- 当前主要问题不再按方向映射错误处理。
- 低速下电机响应存在不稳定现象。
- 多次发送相同短动作时，小车表现可能不完全一致。
- 该现象更可能来自：
  - TT 电机启动死区；
  - 左右电机响应差异；
  - 减速箱间隙；
  - 轮胎 / 地面摩擦；
  - 底盘固件执行层起步补偿不足；
  - 低速短脉冲控制时间过短。

## 6. 之前误判记录

之前曾将低速下的“不动、偏转、左右轮响应不一致”等现象误判为方向映射问题，因此曾尝试修改：

- FastAPI Adapter 映射；
- `/cmd_vel` 与 `/cmd_vel_raw` 发布 topic；
- 前后速度参数；
- `MotionController` timed motion 发布方式。

其中最终应保留的修改：

- `MotionController._run_timed_motion()` 持续发布；
- 过低的 `FORWARD_SPEED` 不再作为最终测试速度；
- mock 测试适配持续发布；
- 文档记录 watchdog 机制。

需要谨慎对待的内容：

- 不再在没有 `rostopic echo` 证据时修改 `linear.x` / `angular.z` 映射。
- 不再仅凭小车低速表现判断方向错误。
- 不再随意切换 `/cmd_vel` 与 `/cmd_vel_raw`。

## 7. 后续排查规则

以后凡是涉及 FastAPI / Agent / MotionController / ROS 运动方向问题，必须按以下顺序排查：

1. 查看 `app.py` / 控制程序日志，确认上层发出的 `linear_x` / `angular_z`。
2. 使用 `rostopic echo` 查看实际 topic 内容。
3. 使用 `rostopic info` 查看 `/cmd_vel` 和相关 topic 是否存在多个 publisher。
4. 检查 launch 中是否存在 `cmd_vel_remap.py` 或其它 remap 节点。
5. 检查是否触发 watchdog 超时自动停车。
6. 如果上层命令和 topic 内容一致，但小车表现不稳定，优先怀疑低速电机执行层问题。
7. 只有在 topic 内容与预期方向明确不一致时，才允许修改 Adapter 映射。

## 8. 当前不建议继续修改的内容

除非后续有新的 `rostopic echo` / `rostopic info` 证据，否则不要继续修改：

- `FastApiRosMotionBackend` 映射；
- `/cmd_vel` 与 `/cmd_vel_raw` 发布 topic；
- `MotionController` 方向语义；
- `AgentMotionBackendAdapter`；
- `line_follow_path_ros.py`；
- `follow_target`；
- `cmd_vel_remap.py`；
- `ymtec_diffcar.launch`。

## 9. 后续可做方向

后续如果要继续优化，优先作为底盘硬件 / 固件执行层现象处理。当前工程范围不包含 STM32 源码、底层 PID、PWM 死区补偿、编码器闭环或固件协议修改。

- 调整应用层最小速度阈值；
- 调整短动作 duration；
- 记录是否需要外部底盘固件支持起步补偿；
- 记录左右电机响应差异；
- 课堂实验中让学生观察低速启动差异。

这些问题不属于 FastAPI 方向映射问题。
