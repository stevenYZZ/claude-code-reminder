#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Claude Code Reminder - VS Code Terminal Bell Edition
适用于 VS Code SSH 远程开发场景

原理：
1. 输出终端响铃字符 (BEL, \a, ASCII 0x07)
2. 通过 SSH 连接透传到本地 VS Code 终端
3. VS Code 终端触发响铃提醒（声音或视觉闪烁）

优势：
- 无需服务器上的音频设备
- 通过 SSH 自动透传到本地
- VS Code 原生支持
- 适合校园网/内网环境

VS Code 设置建议：
在 settings.json 中添加：
{
    "terminal.integrated.enableBell": true,
    "accessibility.signals.terminalBell": {
        "sound": "on"  // 或 "off" 只用视觉提示
    }
}
"""

import json
import sys
import os


def get_project_name():
    """获取当前项目名称"""
    try:
        cwd = os.getcwd()
        project = os.path.basename(cwd)
        if not project or project in ['/', 'root', 'home']:
            return "Claude"
        return project
    except:
        return "Claude"


def send_bell_notification(message):
    """
    发送终端响铃通知

    使用多种方式确保通知被发送：
    1. BEL 字符触发响铃
    2. 在终端显示简短消息
    """
    # 发送 BEL 字符（终端响铃）
    # \a 是 BEL 字符，会触发终端响铃
    print(f"\a", end="", flush=True)

    # 可选：在终端显示简短消息（不影响 Claude Code 工作流）
    # 使用 stderr 避免干扰 stdout
    sys.stderr.write(f"\n🔔 {message}\n")
    sys.stderr.flush()


def main():
    try:
        # 读取 Claude Code 事件
        data = json.load(sys.stdin)
        event = data.get("hook_event_name", "")

        # 只处理关键事件
        if event not in ["Notification", "Stop"]:
            sys.exit(0)

        # 获取项目名称
        project = get_project_name()

        # 生成消息
        messages = {
            'Notification': f"[{project}] 等待确认",
            'Stop': f"[{project}] 任务完成"
        }

        message = messages.get(event)
        if message:
            send_bell_notification(message)

    except Exception:
        # 静默失败，不影响 Claude Code
        pass

    sys.exit(0)


if __name__ == "__main__":
    main()
