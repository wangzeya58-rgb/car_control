#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
robot_memory.py

机器人记忆系统。

作用：

保存：
1. 当前任务
2. 最近任务
3. 最近目标
4. 失败次数
5. 行为历史
"""

import time


class RobotMemory:

    def __init__(self):

        self.reset()

    def reset(self):
        """
        重置记忆。
        """

        self.current_task = None

        self.current_target = None

        self.last_skill = None

        self.last_success_skill = None

        self.failed_count = 0

        self.action_history = []

        self.last_update_time = time.time()

    def update_task(
        self,
        skill,
        target_class=None,
        success=True
    ):
        """
        更新任务记忆。
        """

        self.current_task = skill

        self.current_target = target_class

        self.last_skill = skill

        if success:
            self.last_success_skill = skill
        else:
            self.failed_count += 1

        self.action_history.append({
            "time": time.time(),
            "skill": skill,
            "target_class": target_class,
            "success": success
        })

        # 限制历史长度
        if len(self.action_history) > 20:
            self.action_history.pop(0)

        self.last_update_time = time.time()

    def get_recent_history(self, count=5):
        """
        获取最近行为历史。
        """

        return self.action_history[-count:]

    def to_dict(self):
        """
        转换为标准字典。
        """

        return {
            "current_task": self.current_task,
            "current_target": self.current_target,
            "last_skill": self.last_skill,
            "last_success_skill": self.last_success_skill,
            "failed_count": self.failed_count,
            "recent_history": self.get_recent_history(),
            "last_update_time": self.last_update_time
        }