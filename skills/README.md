# skills

未来用于放置机器人 Skill 层。

目标职责：
- 定义机器人能力接口。
- 把 Agent 解析出的命令转换为后端可执行动作。
- 保持上层 Agent 和底层 Backend 解耦。

后续可迁移 `car_control_agent/robot_skill_api.py`、`car_control_agent/vision_context.py`、`car_control_agent/robot_memory.py`。

当前阶段只做目录准备，不迁移现有代码。
