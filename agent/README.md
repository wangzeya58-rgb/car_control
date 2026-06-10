# agent

未来用于放置 AI Agent 入口和语言交互相关代码。

目标职责：
- HTTP Agent 和 ROS Agent 启动入口。
- 键盘输入、语音输入、LLM 解析、本地规则解析。
- Agent 状态、提示词、LLM 客户端。

后续可迁移 `car_control_agent/main_agent_http.py`、`car_control_agent/main_agent_ros.py`、`car_control_agent/llm_command_parser.py`、`car_control_agent/voice_input.py`、`car_control_agent/llm_api_client.py`。

当前阶段只做目录准备，不迁移现有代码。
