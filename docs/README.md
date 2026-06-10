# car_control 文档入口

这里是新的项目文档入口。当前阶段只建立文档结构，不移动旧文档。

## 推荐文档结构

```text
docs/
├── README.md
├── car_control_project_status.md
├── docs_migration_plan.md
├── project_structure_plan.md
├── run_commands.md
├── current_functions.md
├── architecture.md
├── agent.md
├── ros.md
├── http.md
├── line_follow.md
├── voice_input.md
└── hardware.md
```

## 当前已有文档

- `docs/car_control_project_status.md`：当前工程状态、稳定巡线节点、后续开发边界。
- `docs/project_structure_plan.md`：工程目录结构整理计划。
- `docs/docs_migration_plan.md`：Markdown 文档迁移计划。
- `docs/line_follow_current_status.md`：当前巡线状态基线、历史阶段记录和待确认节点记录。
- `docs/agent_motion_integration_status.md`：Agent / RobotSkillAPI 接入 MotionController 的进度记录。
- `docs/agent_motion_real_test_plan.md`：Agent 短动作低速实车验证计划。
- `docs/fastapi_motion_current_status.md`：FastAPI 当前 topic、Adapter 映射、速度参数、排查规则和低速电机现象边界。
- `docs/fastapi_motion_real_test_plan.md`：FastAPI 运动入口实车验证计划和 curl 测试命令。

## 后续建议补充

- `docs/run_commands.md`：统一启动命令。
- `docs/current_functions.md`：当前功能状态。
- `docs/line_follow.md`：当前巡线稳定版说明。
- `docs/agent.md`：Agent 输入、解析、Skill、Backend 调用链。
- `docs/hardware.md`：ESP32、ROS 底盘、摄像头、雷达连接说明。
