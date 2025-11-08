#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Claude Code Reminder 功能
模拟 Claude Code 发送的事件
"""

import json
import subprocess
import sys

def test_event(event_name, description):
    """测试特定事件"""
    print(f"\n{'='*60}")
    print(f"测试事件: {event_name}")
    print(f"描述: {description}")
    print('='*60)

    # 构造 Claude Code 事件数据
    event_data = {
        "hook_event_name": event_name,
        "cwd": "/home/user/claude-code-reminder"
    }

    # 将事件数据传递给 reminder.py
    try:
        result = subprocess.run(
            ['python3', '/root/.claude/reminder.py'],
            input=json.dumps(event_data),
            text=True,
            capture_output=True,
            timeout=2
        )

        print(f"✓ 事件已发送")
        print(f"  退出码: {result.returncode}")
        if result.stdout:
            print(f"  输出: {result.stdout}")
        if result.stderr:
            print(f"  错误: {result.stderr}")

    except subprocess.TimeoutExpired:
        print("✓ 事件已发送（后台处理中...）")
    except Exception as e:
        print(f"✗ 错误: {e}")

def main():
    print("\n" + "="*60)
    print(" Claude Code Reminder - 功能测试")
    print("="*60)

    # 检查语音工具是否可用
    print("\n检查系统语音工具...")
    for tool in ['espeak', 'spd-say']:
        result = subprocess.run(['which', tool], capture_output=True)
        status = "✓ 已安装" if result.returncode == 0 else "✗ 未安装"
        print(f"  {tool}: {status}")

    # 测试不同的事件
    print("\n" + "-"*60)
    print("开始测试...")
    print("-"*60)

    test_event("Stop", "任务完成事件 - 应该播报 'claude-code-reminder task completed'")

    print("\n等待 2 秒...")
    import time
    time.sleep(2)

    test_event("Notification", "需要确认事件 - 应该播报 'claude-code-reminder needs confirmation'")

    print("\n等待 2 秒...")
    time.sleep(2)

    test_event("OtherEvent", "其他事件 - 应该被忽略（无通知）")

    print("\n" + "="*60)
    print("测试完成！")
    print("="*60)
    print("\n说明:")
    print("- 如果安装了 espeak 或 spd-say，你应该听到语音通知")
    print("- Linux 版本使用英文语音播报")
    print("- 项目名会根据当前目录自动获取")
    print("\n如果想安装语音工具:")
    print("  Ubuntu/Debian: sudo apt-get install espeak")
    print("  Fedora: sudo dnf install espeak")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
