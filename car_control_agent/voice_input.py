#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
voice_input.py

本地离线语音输入层。

优先使用：
    faster-whisper + sounddevice
"""


def listen_once(duration=3):
    """
    录音一次并返回识别文本。

    duration:
        录音时长，单位秒。
    """

    try:
        import numpy as np
        import sounddevice as sd # 录音
        from faster_whisper import WhisperModel # 语音识别
    except ImportError as e:
        raise RuntimeError(
            "语音输入依赖缺失，请安装 faster-whisper、sounddevice、numpy"
        ) from e

    sample_rate = 16000 #採樣率 用whisper推薦的16000Hz

    print(f"开始录音 {duration} 秒...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    print("录音结束，开始识别...")

    audio = np.squeeze(audio)

    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8"
    )

    segments, _ = model.transcribe(
        audio,
        language="zh",
        vad_filter=True
    )

    command = "".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    print(f"识别结果：{command}")

    return command
