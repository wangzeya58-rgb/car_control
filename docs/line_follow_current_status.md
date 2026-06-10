# line_follow_path_ros 当前状态基线

本文档记录当前 `car_control_ros/line_follow_path_ros.py` 的巡线状态、已完成修改、仍存在问题和后续暂停节点，作为后续 `car_control` 工程结构整理的基线说明。

## 路径说明

本文档中的 `~/car_control` 是项目目录示例路径；如果你的项目不在该目录，请替换为自己的项目路径。

## 1. 当前运行入口

```zsh
cd ~/car_control
python3 -m car_control_ros.line_follow_path_ros
```

## 2. 当前已完成的巡线能力

- `path_points` 识别：从 ROI mask 中按水平采样带提取由近到远的路径点。
- `continuous_steering`：根据 `near_offset` 和 `curve_score` 连续计算转向。
- `PASS_CURVE`：圆角通过模式，用于稳定通过圆角。
- `POST_CURVE_RECENTER`：出弯回正模式，用于圆角后接回直线。
- `STRAIGHT_FORWARD_LOCK`：直线小偏差时锁定转向为 0，减少左右微调。
- `STRAIGHT_EDGE_GUARD`：直线大偏移时提前降速纠偏。
- `path_jump_gate`：检测路径点从一侧突然跳到另一侧时强制停车。
- `state_switch` 日志：只在 action 变化时打印状态切换。
- `steer_debug` 日志：按节流频率打印 continuous steering 输出。
- `recenter_cmd` 日志：打印 RECENTER 阶段的动态 boost、转向和前进速度。
- `recenter_exit` / `recenter_hold` 日志：打印 RECENTER 退出或继续保持的原因和上下文。
- 单窗口拼接调试画面：`Line Follow Debug`，左侧 Original，右侧 ROI 和 Mask。

## 3. 当前已知有效的改动

- `STRAIGHT_FORWARD_LOCK` 已减少直线小幅左右微调。
- `STRAIGHT_EDGE_GUARD` 用于 `near_offset` 较大时提前降速纠偏。
- `path_jump_gate` 已能拦截大幅跳线，避免跳到外部线段后继续前进。
- `POST_CURVE_RECENTER` 已不再因为单纯 timeout 提前退出，而是保持到 `offset_stable`。
- 动态 `recenter boost` 已生效，出弯末段的回正强度会随 `curve_score` 减小而减弱。

## 4. 当前仍遗留的问题

- `POST_CURVE_RECENTER` 末段仍可能沿历史方向保持过久。
- 当 `near_offset` 已接近 0 时，`get_post_curve_recenter_action()` 仍可能根据历史 `post_curve_recenter_direction` 返回 `post_curve_recenter_left/right`。
- 后续可考虑增加 `post_curve_recenter_neutral`，让 near 已经接近 0 时不再继续强制沿历史方向回正。
- 底盘低速左右轮不同步、地面摩擦、地图褶皱仍会影响直线稳定性。
- USB 摄像头可能存在掉线问题，需要用 `dmesg` 进一步确认。

## 5. 当前暂停节点

节点名称：

```text
巡线状态机微调节点：RECENTER 动作逻辑待继续
```

后续继续时从这里开始：

- 检查 `get_post_curve_recenter_action()`。
- 考虑在 `near_offset` 接近 0 时引入 `post_curve_recenter_neutral`。
- 不优先修改 ROI / point_count / `STEERING_NEAR_GAIN`。

## 6. 当前结构风险

- `MotionController` 和 `line_follow_path_ros.py` 仍存在重复 `STEERING` 参数。
- `STEERING_SMOOTHING_ALPHA` 通过 monkey patch 覆盖 `MotionController` 全局变量。
- 正常运动 `publish_cmd()` 仍在 `line_follow_path_ros.py` 中直接创建 `Twist` 并发布。
- `ros_backend.stop()` 已接入停车路径。
- 后续需要清理 `MotionController` 参数注入方式，避免继续出现“改了参数但没有生效”的情况。

## 7. 当前不建议立即做的事情

- 不拆 `line_follow_path_ros.py`。
- 不删除旧文件。
- 不合并 `car_control_agent/backend_ros.py` 和新 `backend/ros_backend.py`。
- 不继续大范围修改 `PASS_CURVE` / `POST_CURVE_RECENTER`。
- 不继续盲目调 ROI / point_count。

## 8. 后续建议工作顺序

A. 固化文档。

B. 清理 `MotionController` 参数注入，去掉 monkey patch。

C. 保留 direct `Twist` 发布，暂不切 backend publish。

D. 再继续 agent / skills / backend 层整理。

## 9. 早期巡线阶段记录

### 一、阶段记录名称

```text
line_follow_stable_node_2026_06_03_recenter_fast_exit
```

### 二、阶段记录状态

- 启动直线段基本稳定，当前没有回到最早那种启动阶段明显偏移、反复 `stop_lost` 的老问题。
- `straight_forward_lock` 弱修正已生效，小偏差阶段不再完全 `turn=0`。
- `straight_bias_guard` 可处理中等偏移，避免等到 `straight_edge_guard` 才急救。
- `straight_edge_guard` 保留作为边缘急救状态。
- `path_jump_lost_latch` 已用于异常跳线后的安全锁定。
- `post_curve_recenter` 新增 `STRAIGHT` 快速退出 / 最大时间退出，不再长时间霸占控制。
- 当前整体状态接近之前较稳定节点，可以作为后续小步修改的基线。

### 三、已完成修改

1. `straight_forward_lock` 从 `turn=0` 改为弱修正。
   - 保留直线稳定能力。
   - 避免小偏差完全不修正。
   - `forward` 当前使用 `0.480`。
   - `weak_turn` 使用小幅纠偏。

2. `straight_bias_guard` 已新增。
   - 用于处理中等偏移。
   - 避免等到 `edge_guard` 才进行大偏移急救。

3. `path_jump_lost_latch` 已新增。
   - `path_jump_gate` 后锁定 `stop_lost`。
   - 避免 `post_curve_recenter` / `lost_recovery` / `action_hold` 接管导致异常抖动。

4. `post_curve_recenter` 已新增 `STRAIGHT` 快速退出逻辑。
   - `road_state == STRAIGHT` 后，可以更快退出 `recenter`。
   - 新增 `straight_fast_exit` / `straight_max_time` 退出原因。
   - `recenter_cmd` 日志已节流。
   - 减少 `recenter` 长时间霸占控制。

### 四、当前关键日志特征

- `straight_forward_lock` 正常出现，例如：

```text
straight_forward_lock | near:... | mid:... | far:... | curve:... | stable_count:3 | forward:0.480 | weak_turn:...
```

- `recenter_exit | reason:straight_max_time` 能出现，例如：

```text
recenter_exit | reason:straight_max_time | road:STRAIGHT | ...
```

- `post_curve_recenter_left` 能切回 `continuous_steering`，例如：

```text
state_switch | from:post_curve_recenter_left | to:continuous_steering | ...
```

- `path_jump_gate` 不再是当前主要问题。
- 正常直线段主要处于 `continuous_steering`。
- 不再出现启动即严重偏移后反复 `stop_lost` 的老问题。

### 五、当前剩余问题

以下作为未完成优化项记录，本节点不继续修改：

1. 出弯后仍可能出现连续状态切换：

```text
post_curve_recenter_left
-> continuous_steering
-> straight_bias_guard_left
-> continuous_steering
```

2. `straight_max_time` 可能略早释放。
   - 典型表现是 `recenter_exit` 后 `far_offset` 仍偏，随后进入 `straight_bias_guard`。

3. 偶尔仍有非电机原因的轻微抖动。
   - 当前判断主要来自状态切换，不是 TT 电机本身。

4. 速度体感仍可优化。
   - 当前不建议优先调全局 `FORWARD_SPEED`。

### 六、下一步建议

后续优先方向：

微调 `post_curve_recenter` 的 `straight_max_time` 强制退出条件。

建议方向：

1. `straight_max_time` 退出时增加 `far_offset` 或 `curve_score` 约束。
2. 避免 `far_offset` 仍明显偏时过早退出 `recenter`。
3. 减少 `recenter -> continuous_steering -> straight_bias_guard` 的连续切换。
4. 保持 `straight_forward_lock`、`path_jump_lost_latch`、`bias_guard`、`edge_guard` 不变。

### 七、禁止事项

- 不要回退 `straight_forward_lock` 弱修正。
- 不要回退 `path_jump_lost_latch`。
- 不要回退 `post_curve_recenter` 的 `STRAIGHT` 快速退出。
- 不要同时修改多个 guard。
- 不要大范围重构。
- 不要修改 `line_follow_path_ros.py` 之外的文件，除非明确要求。
- 不要修改 Agent / `MotionController` / Backend。
- `line_follow_path_ros.py` 当前作为巡线稳定基线，后续每次修改必须单点进行。

### 八、验证记录

- 实车视频历史记录：

```text
/home/zyw/2026-06-03 18-29-17.mkv
```

该路径为原始开发环境中的历史测试视频路径，不作为当前运行路径。

- 日志特征：
  - `straight_forward_lock` 正常触发。
  - `recenter_exit | reason:straight_max_time` 出现。
  - `post_curve_recenter_left` 能回到 `continuous_steering`。
  - 两个圆角可通过。
  - 整体接近可接受稳定状态。

## 待确认巡线阶段记录：line_follow_stage_node_2026_06_05_speed_profile_v2

### 节点名称

```text
line_follow_stage_node_2026_06_05_speed_profile_v2
```

### 当前记录定位

该节点名为历史阶段记录 / 待确认巡线节点名，不作为最终冻结依据。

当前可以确认的是：

- 当前巡线主文件 / 当前修改基线 / 当前推荐运行入口：`car_control_ros/line_follow_path_ros.py`
- 巡线备份文件：`car_control_ros/line_follow_ros.py`
- `car_control_ros/line_follow_ros.py` 保留，不作为当前推荐启动入口，也不归类为删除候选。

- 直线弱修正已比例化。
- `start_align` 已采用一次性 `done` 锁，避免启动对齐反复进入。
- `pre_curve_transition` 已用于抑制进弯前 `straight_bias_guard` 抢接管。
- `pass_curve` / `post_curve_recenter` 激活时，`straight_bias_guard` / `straight_edge_guard` 不再抢占。
- `post_curve_recenter` 已加入独立 turn smoothing。
- 当前速度参数曾记录为从低速调试版提升到第二档最终候选速度。
- 实测一圈约 1 分 30 秒，速度和观感可用于阶段展示。
- 正常路线中未出现 `path_jump_gate` / `stop_lost`。
- 末段出现的 `straight_edge_guard_right` 由数据线识别和轮子被卡导致，不作为算法失稳问题。

### 当前速度参数

```python
STEERING_BASE_FORWARD_SPEED = 0.58
STEERING_MIN_FORWARD_SPEED = 0.36
STRAIGHT_FORWARD_LOCK_FORWARD_SPEED = 0.58
CURVE_FORWARD_SPEED = 0.50
POST_CURVE_RECENTER_FORWARD_SCALE = 1.05
POST_CURVE_RECENTER_MIN_FORWARD_SPEED = 0.32
```

这些参数为该历史阶段记录中的速度 profile。第三档和第四档速度已测试，不作为该记录中的稳定速度：

- 第三档存在 `path_jump_gate` / `stop_lost` / `straight_edge_guard` 风险。
- 第四档弯道后 `post_curve_recenter` 无法可靠回正，`near/mid/far` 接近 ROI 边缘。
- 因此该记录中以第二档为准，不建议继续提高全局速度。是否作为当前最终冻结速度仍待确认。

### 当前测试结论

- 当前版本可完整运行一圈。
- 一圈时间约 1 分 30 秒。
- 过弯和回正现场观感较流畅。
- 正常路线中未出现 `path_jump_gate` / `stop_lost`。
- 末段异常由数据线干扰导致，不计入算法问题。
- 当前版本当时可作为阶段节点保存；是否作为当前最终冻结节点仍待确认。
- 后续若继续优化，应优先围绕左右弯一致性和课堂实验参数展开，不建议继续叠加新的 guard。

### 保留课堂实验问题：左右转不对称

当前观察到左转和右转轨迹存在差异：

- 右转时，线段基本保持在小车中心附近。
- 左转时，更容易出现右轮压线行驶。

该问题暂不在该历史阶段记录中继续修改，作为后续课堂实验 / 学生调参任务保留。

建议课堂实验方向：

- 分析 `pass_curve_left` / `pass_curve_right` 的转向输出差异。
- 分析 `post_curve_recenter_left` / `post_curve_recenter_right` 的回正效果差异。
- 尝试增加左右弯独立补偿参数，例如：
  - `LEFT_CURVE_TURN_SCALE`
  - `RIGHT_CURVE_TURN_SCALE`
  - `POST_CURVE_RECENTER_LEFT_TURN_SCALE`
  - `POST_CURVE_RECENTER_RIGHT_TURN_SCALE`

对比修改前后：

1. 线段是否更接近车体中心。
2. 左转是否仍右轮压线。
3. `near/mid/far offset` 是否更接近 0。
4. 是否减少 recenter 后 `straight_bias_guard_enter`。
5. 是否引入 `path_jump_gate` / `stop_lost` 风险。

该问题的教学价值：

- 让学生理解差分底盘左右电机不一致、摄像头安装偏差、转向增益和路径跟踪之间的关系。
- 让学生通过参数实验理解“修改前后对比”的工程调试流程。
- 让学生学习如何通过日志中的 `near_offset` / `mid_offset` / `far_offset` / `curve_score` 判断巡线效果。
