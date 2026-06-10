# Run Commands

## Path Notes

`~/car_control` is the project path used in the original test environment. If your checkout is elsewhere, replace it with your own project path.

`~/car_bag_ws` is the ROS workspace path used in examples. If your ROS workspace is different, replace it with your own catkin workspace path, such as `~/catkin_ws`.

Any historical `/home/zyw/...` path should be treated as an original development environment example, not a required path.

## Voice / HTTP Agent

Use this when the PC is connected to the ESP32-S3 hotspot. This mode does not call the LLM.

```bash
cd ~/car_control
python3 car_control_agent/main_agent_http.py
```

The program asks for an input mode:

```text
1. Keyboard input
2. Voice input
```

HTTP backend target:

```text
http://192.168.4.1
```

## Agent Test Entry

`test.py` is the current unified test entry for HTTP local-rule testing.

```bash
cd ~/car_control
python3 car_control_agent/test.py
```

## ROS Agent

Use this for wired ROS experiments where external network access is available.

```bash
cd ~/car_control/car_control_agent
python3 main_agent_ros.py
```

ROS mode keeps LLM enabled by default and falls back to local rules when LLM parsing fails.

## Hardware Debug / Legacy Entrypoints

这些命令仅用于硬件调试或历史实验，不属于当前推荐启动流程。

`camera_ros.py` 为相机调试保留脚本，`lidar_ros.py` 为雷达调试保留脚本，`main_fusion_ros.py` 为早期视觉 / 雷达融合实验入口。使用前需确认依赖、话题和当前硬件状态。

```bash
cd ~/car_control/car_control_ros
python3 main_fusion_ros.py
```

## Current Recommended Entrypoints

```bash
# 巡线
cd ~/car_control
python3 -m car_control_ros.line_follow_path_ros

# FastAPI
cd ~/car_control
uvicorn app:app --host 0.0.0.0 --port 8000

# Agent ROS
cd ~/car_control
python3 -m car_control_agent.main_agent_ros

# Agent HTTP
cd ~/car_control
python3 -m car_control_agent.main_agent_http
```

## HTTP Vision Main

```bash
cd ~/car_control/car_control_http
python3 main_http.py
```

## Voice Virtual Environment

Activate:

```bash
source .venv/bin/activate
```

Deactivate:

```bash
deactivate
```

Run without activation:

```bash
python3 car_control_agent/main_agent_http.py
```

## Requirements Export

Export the current voice environment:

```bash
cd ~/car_control
python3 -m pip freeze > requirements_voice.txt
```

## ESP32 Firmware

Build:

```bash
cd ~/car_control/esp32_src/usb_camera_mic_spk_wzy
source ~/esp/esp-idf/export.sh
idf.py build
```

If your ESP-IDF is installed elsewhere, replace `~/esp/esp-idf/export.sh` with your local ESP-IDF export path.

Flash:

```bash
idf.py -p /dev/ttyACM0 flash
```

Monitor:

```bash
idf.py -p /dev/ttyACM0 monitor
```
