#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2
import time
import csv
import os

from ultralytics import YOLO

from config_http import *
from vision_yolo_http import detect_target_info
from behavior_http import behavior_control
from car_api_http import stop


def main():
   

    print("启动 main_http")
    print("功能：")
    print("1. YOLO 中间区域检测")
    print("2. HTTP 无线控制")
    print("3. 视觉行为决策")
    print("4. LOST_HOLD 目标丢失保持")
    print("按 ESC 退出")

    model = YOLO(YOLO_MODEL_PATH)

    cap = cv2.VideoCapture(CAMERA_SOURCE)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    if not cap.isOpened():
        print("摄像头打开失败")
        return

    os.makedirs(LOG_DIR, exist_ok=True)

    log_path = os.path.join(
        LOG_DIR,
        time.strftime("http_log_%Y%m%d_%H%M%S.csv")
    )

    log_file = open(
        log_path,
        "w",
        newline="",
        encoding="utf-8"
    )

    log_writer = csv.writer(log_file)

    log_writer.writerow([
        "time",
        "control_state",
        "confirmed_target",
        "target_offset"
    ])

    print("日志文件:", log_path)

    target_count = 0
    no_target_count = 0

    confirmed_target = False

    last_print_time = 0

    try:
        while True:

            ret, frame = cap.read()

            if not ret:
                print("摄像头读取失败")
                time.sleep(0.05)
                continue

            vision_result = detect_target_info(
                frame,
                model
            )

            frame = vision_result["frame"]
            has_target_center = vision_result["has_target_center"]
            target_offset = vision_result["target_offset"]

            if has_target_center:
                target_count += 1
                no_target_count = 0
            else:
                no_target_count += 1
                target_count = 0

            if target_count >= TARGET_COUNT_LIMIT:
                confirmed_target = True

            elif no_target_count >= NO_TARGET_COUNT_LIMIT:
                confirmed_target = False

            result = behavior_control(
                confirmed_target,
                target_offset
            )

            control_state = result["control_state"]
            result_target_offset = result["target_offset"]

            now = time.time()

            log_writer.writerow([
                now,
                control_state,
                confirmed_target,
                result_target_offset
            ])

            if now - last_print_time >= PRINT_INTERVAL:
                print(
                    f"STATE:{control_state} | "
                    f"TARGET:{confirmed_target} | "
                    f"OFFSET:{result_target_offset}"
                )

                last_print_time = now

            status_color = (
                (0, 0, 255)
                if control_state in ["STOP_CENTER"]
                else (0, 255, 0)
            )

            cv2.putText(
                frame,
                f"STATE:{control_state}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                status_color,
                2
            )

            cv2.putText(
                frame,
                f"TARGET:{confirmed_target}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            if result_target_offset is not None:
                offset_text = f"Offset:{result_target_offset:.2f}"
            else:
                offset_text = "Offset:None"

            cv2.putText(
                frame,
                offset_text,
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.imshow(
                "Main HTTP",
                frame
            )

            key = cv2.waitKey(1)

            if key == 27:
                print("ESC退出")
                break

    except KeyboardInterrupt:
        print("Ctrl+C退出，执行安全停车")

    finally:
        for _ in range(10):
            stop()
            time.sleep(0.05)

        log_file.close()
        print("日志已保存")

        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()