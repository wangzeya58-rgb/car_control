# backend

未来用于放置机器人后端适配层。

目标职责：
- 统一封装 HTTP Backend 和 ROS Backend。
- 隔离 Agent / Skill 层与具体硬件通信方式。
- 后续可迁移 `car_control_agent/backend_http.py`、`car_control_agent/backend_ros.py`、`car_control_http/car_api_http.py`、`car_control_ros/car_api_ros.py`。

当前阶段只做目录准备，不迁移现有代码。
