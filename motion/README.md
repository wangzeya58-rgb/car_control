# motion

未来用于放置运动控制和巡线控制相关代码。

目标职责：
- 管理 `/cmd_vel` 输出策略。
- 承载巡线 motion controller。
- 拆分当前 `line_follow_path_ros.py` 中的控制逻辑、状态机和安全停车逻辑。

后续优先新增 `motion_controller.py`，再逐步从 `car_control_ros/line_follow_path_ros.py` 中拆分控制层。

当前阶段只做目录准备，不迁移现有代码。
