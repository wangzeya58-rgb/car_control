# Markdown 文档整理迁移计划

## 目标

建立新的 `docs/` 文档体系，同时保留旧 Markdown 文件作为历史资料。

本阶段只做规划：

- 不删除任何 `.md` 文件。
- 不移动任何旧文档。
- 新建 `archive/docs_old/` 作为后续归档位置。
- 新建 `docs/docs_migration_plan.md` 记录迁移建议。
- 更新 `docs/README.md` 作为新文档入口。

## 当前已有 Markdown 文件列表

### 项目主文档

| 路径 | 文件名 | 大致用途 | 建议迁移到新 docs | 建议归档到 archive/docs_old |
|---|---|---|---|---|
| `README.md` | `README.md` | 当前项目主入口说明 | 是，内容应重写并保留根目录入口 | 否 |
| `RUN_COMMANDS.md` | `RUN_COMMANDS.md` | 运行命令记录 | 是，整理为 `docs/run_commands.md` | 旧版可归档 |
| `CURRENT_FUNCTIONS.md` | `CURRENT_FUNCTIONS.md` | 当前功能状态说明 | 是，整理为 `docs/current_functions.md` | 旧版可归档 |
| `docs/README.md` | `README.md` | 新 docs 入口 | 已在新 docs 中 | 否 |
| `docs/project_structure_plan.md` | `project_structure_plan.md` | 工程结构整理计划 | 已在新 docs 中 | 否 |
| `docs/docs_migration_plan.md` | `docs_migration_plan.md` | 本迁移计划 | 已在新 docs 中 | 否 |

### 新结构占位 README

| 路径 | 文件名 | 大致用途 | 建议迁移到新 docs | 建议归档到 archive/docs_old |
|---|---|---|---|---|
| `agent/README.md` | `README.md` | 未来 Agent 目录用途说明 | 否，保留在目录内 | 否 |
| `backend/README.md` | `README.md` | 未来 Backend 目录用途说明 | 否，保留在目录内 | 否 |
| `motion/README.md` | `README.md` | 未来 Motion 目录用途说明 | 否，保留在目录内 | 否 |
| `perception/README.md` | `README.md` | 未来 Perception 目录用途说明 | 否，保留在目录内 | 否 |
| `skills/README.md` | `README.md` | 未来 Skills 目录用途说明 | 否，保留在目录内 | 否 |
| `examples/README.md` | `README.md` | 未来 Examples 目录用途说明 | 否，保留在目录内 | 否 |
| `tests/README.md` | `README.md` | 未来 Tests 目录用途说明 | 否，保留在目录内 | 否 |
| `archive/README.md` | `README.md` | Archive 目录用途说明 | 否，保留在目录内 | 否 |

### ESP32 工程文档

| 路径 | 文件名 | 大致用途 | 建议迁移到新 docs | 建议归档到 archive/docs_old |
|---|---|---|---|---|
| `esp32_src/usb_camera_mic_spk_wzy/README.md` | `README.md` | ESP32 固件工程说明 | 部分内容整理进 `docs/hardware.md` | 原文件保留 |

### ESP32 managed_components 第三方文档

以下文档属于 ESP-IDF managed components 或第三方组件，不建议迁移到项目 `docs/`，也不建议手动归档；它们应随 ESP32 工程依赖保留在原位置。

| 路径范围 | 大致用途 | 建议处理 |
|---|---|---|
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__button/**/*.md` | Espressif button 组件文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__cmake_utilities/**/*.md` | Espressif CMake 工具文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__esp32_s3_usb_otg/**/*.md` | ESP32-S3 USB OTG 组件文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__esp_lvgl_port/**/*.md` | LVGL port 组件文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__led_strip/**/*.md` | LED strip 组件文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/espressif__usb_stream/**/*.md` | USB stream 组件文档 | 保留原位，不维护 |
| `esp32_src/usb_camera_mic_spk_wzy/managed_components/lvgl__lvgl/**/*.md` | LVGL 第三方库文档 | 保留原位，不维护 |

### Python 虚拟环境第三方文档

以下文档属于 `.venv_voice39` 安装包，不属于本项目维护范围。

| 路径范围 | 大致用途 | 建议处理 |
|---|---|---|
| `.venv_voice39/lib/python3.9/site-packages/**/*.md` | Python 包许可证、模板、第三方说明 | 保留原位，不迁移，不归档 |

## 每个文件建议处理方式

### 需要迁移或重写到 docs 的文档

| 当前文件 | 目标文件 | 处理方式 |
|---|---|---|
| `README.md` | `README.md` + `docs/architecture.md` | 根目录保留简洁入口，详细架构迁入 docs |
| `RUN_COMMANDS.md` | `docs/run_commands.md` | 重写为标准启动命令文档 |
| `CURRENT_FUNCTIONS.md` | `docs/current_functions.md` | 重写为当前功能状态文档 |
| `esp32_src/usb_camera_mic_spk_wzy/README.md` | `docs/hardware.md` | 提取硬件连接和固件烧录信息 |
| 无 | `docs/line_follow.md` | 新写当前 `line_follow_path_ros.py` 稳定版说明 |
| 无 | `docs/agent.md` | 新写 Agent 输入、解析、Skill、Backend 调用链 |
| 无 | `docs/ros.md` | 新写 ROS 版本启动和话题说明 |
| 无 | `docs/http.md` | 新写 HTTP 版本启动和 ESP32 热点说明 |
| 无 | `docs/voice_input.md` | 新写 Whisper 语音输入说明 |

### 只保留原位的文档

| 当前文件 | 原因 |
|---|---|
| `agent/README.md` | 目录用途说明，适合保留原位 |
| `backend/README.md` | 目录用途说明，适合保留原位 |
| `motion/README.md` | 目录用途说明，适合保留原位 |
| `perception/README.md` | 目录用途说明，适合保留原位 |
| `skills/README.md` | 目录用途说明，适合保留原位 |
| `examples/README.md` | 目录用途说明，适合保留原位 |
| `tests/README.md` | 目录用途说明，适合保留原位 |
| `archive/README.md` | 目录用途说明，适合保留原位 |
| `docs/project_structure_plan.md` | 已是 docs 规划文档 |
| `docs/docs_migration_plan.md` | 本文档 |

### 只归档不再维护的旧文档

| 当前文件 | 建议 |
|---|---|
| `RUN_COMMANDS.md` | 后续生成 `docs/run_commands.md` 后，可复制到 `archive/docs_old/RUN_COMMANDS.md` 作为历史记录 |
| `CURRENT_FUNCTIONS.md` | 后续生成 `docs/current_functions.md` 后，可复制到 `archive/docs_old/CURRENT_FUNCTIONS.md` 作为历史记录 |

注意：本阶段不执行复制或移动。

## 新 docs 目录结构

建议目标结构：

```text
docs/
├── README.md
├── docs_migration_plan.md
├── project_structure_plan.md
├── architecture.md
├── run_commands.md
├── current_functions.md
├── agent.md
├── skills.md
├── backend.md
├── motion.md
├── perception.md
├── line_follow.md
├── ros.md
├── http.md
├── voice_input.md
└── hardware.md
```

## 新 README.md 应该包含哪些入口

`docs/README.md` 应作为文档导航页，至少包含：

- 项目总览：`architecture.md`
- 启动命令：`run_commands.md`
- 当前功能：`current_functions.md`
- Agent 使用：`agent.md`
- ROS 后端：`ros.md`
- HTTP 后端：`http.md`
- 巡线稳定版：`line_follow.md`
- 语音输入：`voice_input.md`
- 硬件说明：`hardware.md`
- 工程结构计划：`project_structure_plan.md`
- 文档迁移计划：`docs_migration_plan.md`

## 哪些文档需要重新写

建议优先重写：

1. `docs/line_follow.md`
   - 说明 `car_control_ros/line_follow_path_ros.py` 当前稳定版。
   - 解释 path_points、continuous steering、PASS_CURVE、POST_CURVE_RECENTER、START_ALIGN。

2. `docs/run_commands.md`
   - 统一记录 zsh 环境下启动命令。
   - 包括 ROS launch、巡线、Agent HTTP、Agent ROS、语音测试。

3. `docs/current_functions.md`
   - 重新整理当前已经验证的功能。
   - 区分 HTTP、ROS、Agent、巡线、YOLO 跟随。

4. `docs/architecture.md`
   - 说明 backend / motion / perception / skills / agent / hardware 分层。

5. `docs/hardware.md`
   - 说明 ESP32、ROS 底盘、hub/USB、摄像头、雷达、麦克风。

## 哪些旧文档只归档不再维护

建议只归档、不再维护：

- `RUN_COMMANDS.md`
- `CURRENT_FUNCTIONS.md`

原因：

- 这两个文件是实验阶段形成的根目录文档。
- 后续应由 `docs/run_commands.md` 和 `docs/current_functions.md` 接管。
- 根目录只保留 `README.md` 作为简洁入口。

第三方文档不归档、不维护：

- `esp32_src/usb_camera_mic_spk_wzy/managed_components/**/*.md`
- `.venv_voice39/lib/python3.9/site-packages/**/*.md`

这些文件属于依赖包或组件文档，保留原位即可。

## 当前阶段结论

本阶段已经建立：

```text
docs/
archive/docs_old/
```

但没有移动旧文档。

下一阶段建议先新写：

1. `docs/line_follow.md`
2. `docs/run_commands.md`
3. `docs/current_functions.md`
4. `docs/architecture.md`

