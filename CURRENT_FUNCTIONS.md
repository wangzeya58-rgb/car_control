# Current Functions

## Input Layer

Keyboard input:

- `main_agent_http.py`
- `main_agent_ros.py`
- `test.py`

Voice input:

- `car_control_agent/voice_input.py`
- Uses local offline `faster-whisper + sounddevice`.
- Uses `VOICE_INPUT_DEVICE` in `config_agent.py`.
- `VOICE_INPUT_DEVICE = None` means automatic input device selection.
- An integer value fixes the sounddevice input device ID.

HTTP mode:

- Does not call LLM.
- Uses `parse_llm_command(..., use_llm=False)`.
- Intended for ESP32 hotspot mode where the PC has no external network.

ROS mode:

- Uses LLM first.
- Falls back to local rules.
- Intended for wired experiments where external network access is available.

## Skill Layer

Main file:

- `car_control_agent/robot_skill_api.py`

Current skills:

- `set_led_color`
- `follow_target`
- `search_target`
- `stop_robot`
- `move_forward_short`
- `turn_left_short`
- `turn_right_short`
- `get_robot_status`

State helpers:

- `vision_context.py`
- `robot_memory.py`
- `agent_state.py`

## Backend Layer

HTTP backend:

- `car_control_agent/backend_http.py`
- `car_control_agent/led_api_http.py`
- Calls ESP32 HTTP APIs.

ROS backend:

- `car_control_agent/backend_ros.py`
- Publishes ROS movement commands through existing ROS control wrappers.

## Execution Layer

ESP32 HTTP endpoints:

- `GET /control?linear=xx&angular=xx`
- `GET /led?color=red`
- `GET /led?color=green`
- `GET /led?color=blue`
- `GET /led?color=yellow`
- `GET /led?color=purple`
- `GET /led?color=off`
- `GET /capture`
- `GET /stream` on port `81`
- `GET /scan`

ROS execution:

- Camera topic: `/usb_cam/image_raw`
- Lidar topic: `/scan`
- Control topic: `/cmd_vel`

YOLO modules:

- `car_control_ros/vision_yolo_ros.py`
- `car_control_http/vision_yolo_http.py`

Behavior modules:

- `car_control_ros/behavior_fusion.py`
- `car_control_http/behavior_http.py`

## Current Local Rules

LED:

- red: `红灯`, `红色`, `紅燈`, `紅色`, `red`
- green: `绿灯`, `绿色`, `綠燈`, `綠色`, `green`
- blue: `蓝灯`, `蓝色`, `藍燈`, `藍色`, `blue`
- yellow: `黄灯`, `黄色`, `黃燈`, `黃色`, `yellow`
- purple: `紫灯`, `紫色`, `紫燈`, `purple`
- off: `关灯`, `灯关掉`, `關燈`, `燈關掉`, `off`

Movement:

- stop: `stop`, `停`, `停止`, `别动`
- forward: `forward`, `前进`, `往前`, `向前`
- left: `left`, `左转`, `向左`
- right: `right`, `右转`, `向右`

Target tasks:

- search: `search`, `找`, `寻找`, `搜索`
- follow: `follow`, `跟随`, `跟着`, `追踪`

Target classes:

- person: `person`, `人`, `人体`, `行人`
- bottle: `bottle`, `瓶子`, `水瓶`
- chair: `chair`, `椅子`
- backpack: `backpack`, `背包`, `书包`
- cup: `cup`, `杯子`

Status:

- `status`, `状态`

## Verified Functions

- ESP32-S3 firmware builds and flashes with ESP-IDF.
- ESP32 starts SoftAP at `192.168.4.1`.
- HTTP server starts on port `80`.
- Stream server starts on port `81`.
- WS2812 initializes successfully.
- `/led` supports manual override so automatic status LED updates do not immediately overwrite user-selected color.
- HTTP Agent supports keyboard and voice input.
- HTTP Agent uses local rules only and does not call LLM.
- ROS Agent keeps LLM-first parsing with local-rule fallback.
- Voice environment exists at `.venv_voice39`.
- Whisper `small` model has been downloaded and can load offline.

