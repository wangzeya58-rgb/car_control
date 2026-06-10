# perception

未来用于放置感知层代码。

目标职责：
- 摄像头图像处理。
- YOLO 目标检测。
- 雷达数据处理。
- 巡线路径点提取和 road_state 判断。

后续可迁移 `car_control_ros/vision_yolo_ros.py`、`car_control_http/vision_yolo_http.py`、`camera_ros.py`、`lidar_ros.py`，以及从 `line_follow_path_ros.py` 中拆出的 path_points 识别逻辑。

当前阶段只做目录准备，不迁移现有代码。
