#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import requests

from prompt_template import ROBOT_COMMAND_SYSTEM_PROMPT
from config_agent import (
    LLM_API_URL,
    LLM_API_KEY,
    LLM_MODEL_NAME,
    LLM_TIMEOUT
)


def call_llm_for_command(user_command, robot_status=None):
    """
    调用大模型，把自然语言转换成标准机器人技能指令。

    user_command:
        用户输入的自然语言命令。

    返回：
        dict，例如：
        {
            "skill": "search_target",
            "target_class": "bottle"
        }
    """
  
    
    # 如果没有提供机器人状态，使用空字典
    if robot_status is None:
        robot_status = {}

    user_content = {
        "user_command": user_command,
        "robot_status": robot_status
    }

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json"
    }

    # 用戶當前輸入和機器人狀態
    payload = {
        "model": LLM_MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": ROBOT_COMMAND_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": json.dumps(
                    user_content,
                    ensure_ascii=False
                )
            }
        ],
        "temperature": 0
    }

    try:
        response = requests.post(
            LLM_API_URL,
            headers=headers,
            json=payload,
            timeout=LLM_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        content = data["choices"][0]["message"]["content"]

        parsed = json.loads(content)

        return parsed

    except Exception as e:
        return {
            "skill": "unknown",
            "error": str(e),
            "raw_command": user_command
        }