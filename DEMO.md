# Claude Code Reminder - 环境复现演示

## 📋 已完成的配置步骤

### 1. ✅ 环境检查
```bash
# Claude Code 配置目录已存在
~/.claude/
├── settings.json          # 主配置文件
├── reminder.py            # 提醒脚本（新增）
└── stop-hook-git-check.sh # 原有的 git 检查钩子
```

### 2. ✅ 脚本安装
已将 Linux 版本的提醒脚本复制到：
```
/root/.claude/reminder.py
```

脚本功能：
- 监听 Claude Code 的 `Stop` 和 `Notification` 事件
- 自动获取当前项目名称
- 使用 espeak 或 spd-say 进行语音播报
- 静默失败，不影响 Claude Code 正常运行

### 3. ✅ 配置更新
已更新 `~/.claude/settings.json`，添加了两个 hooks：

```json
{
  "hooks": {
    "Stop": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "~/.claude/stop-hook-git-check.sh"
          }
        ]
      },
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 /root/.claude/reminder.py",
            "timeout": 1
          }
        ]
      }
    ],
    "Notification": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 /root/.claude/reminder.py",
            "timeout": 1
          }
        ]
      }
    ]
  }
}
```

### 4. ✅ 测试验证
创建了测试脚本 `test_notification.py`，模拟 Claude Code 事件：
- ✓ Stop 事件正常触发
- ✓ Notification 事件正常触发
- ✓ 其他事件被正确忽略

## 🔄 工作流程演示

### Claude Code 任务完成时

```
┌─────────────────────────────────────────┐
│  用户在终端运行 Claude Code 命令        │
│  $ claude "重构代码"                    │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  Claude Code 执行任务...                │
│  [████████████████] 100%                │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  Claude Code 触发 "Stop" 事件           │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  执行配置的 hooks:                      │
│  1. stop-hook-git-check.sh (git 检查)   │
│  2. reminder.py (通知提醒) ← 新增      │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  reminder.py 工作流程:                  │
│  1. 读取事件数据 (JSON from stdin)      │
│  2. 检查事件类型 (Stop/Notification)    │
│  3. 获取项目名 (claude-code-reminder)   │
│  4. 生成提醒消息                        │
│  5. 调用语音工具播报                    │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  🔊 语音播报:                           │
│  "claude-code-reminder task completed"  │
└─────────────────────────────────────────┘
```

### Claude Code 需要确认时

```
┌─────────────────────────────────────────┐
│  Claude Code 执行中遇到需要用户确认     │
│  "是否要继续执行？"                     │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  触发 "Notification" 事件               │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  reminder.py 处理:                      │
│  - 事件类型: Notification               │
│  - 项目名: claude-code-reminder         │
│  - 消息: needs confirmation             │
└─────────────────────────────────────────┘
                  ↓
┌─────────────────────────────────────────┐
│  🔊 语音播报:                           │
│  "claude-code-reminder needs            │
│   confirmation"                         │
└─────────────────────────────────────────┘
```

## 📊 reminder.py 核心代码解析

### 获取项目名
```python
def get_project_name():
    cwd = os.getcwd()
    project = os.path.basename(cwd)
    # 当前目录: /home/user/claude-code-reminder
    # 返回: "claude-code-reminder"
    return project
```

### 语音播报（优先级降级）
```python
def speak(text):
    # 1. 尝试 espeak (快速、轻量)
    try:
        subprocess.Popen(['espeak', '-s', '160', text])
        return
    except:
        pass

    # 2. 回退到 spd-say (speech-dispatcher)
    try:
        subprocess.Popen(['spd-say', text])
    except:
        pass  # 静默失败
```

### 事件处理主逻辑
```python
def main():
    # 从 stdin 读取 Claude Code 发送的 JSON
    data = json.load(sys.stdin)
    # 例如: {"hook_event_name": "Stop", "cwd": "/path/to/project"}

    event = data.get("hook_event_name", "")

    # 只处理关键事件
    if event not in ["Notification", "Stop"]:
        sys.exit(0)  # 忽略其他事件

    project = get_project_name()

    messages = {
        'Notification': f"{project} needs confirmation",
        'Stop': f"{project} task completed"
    }

    message = messages.get(event)
    if message:
        speak(message)  # 语音播报
```

## 🎯 实际使用场景模拟

### 场景 1：同时运行多个项目

```bash
# 终端 1 - backend 项目
cd ~/projects/backend
claude "重构认证系统"
# ... 10 分钟后自动完成
🔊 "backend task completed"

# 终端 2 - frontend 项目
cd ~/projects/frontend
claude "优化首页性能"
# ... 需要用户确认
🔊 "frontend needs confirmation"

# 终端 3 - docs 项目
cd ~/projects/docs
claude "更新 API 文档"
# ... 5 分钟后完成
🔊 "docs task completed"
```

你可以专注在当前工作，听到通知后再切换到对应的终端！

## 📝 测试结果

运行 `test_notification.py` 的结果：
- ✅ Stop 事件：脚本成功接收并处理
- ✅ Notification 事件：脚本成功接收并处理
- ✅ 其他事件：正确忽略
- ✅ 退出码：0（正常）
- ⚠️  语音输出：需要安装 espeak/spd-say

## 🛠️ 完整的安装命令（供参考）

如果在有 sudo 权限的 Linux 系统上：

```bash
# 1. 克隆或下载项目
git clone https://github.com/stevenYZZ/claude-code-reminder.git
cd claude-code-reminder

# 2. 运行安装脚本
./install.sh

# 3. 安装语音工具（可选）
# Ubuntu/Debian:
sudo apt-get install espeak

# Fedora:
sudo dnf install espeak

# 4. 测试
python3 test_notification.py
```

## ✅ 当前环境状态

- ✅ 配置文件已更新
- ✅ 提醒脚本已安装
- ✅ Hooks 已配置
- ✅ 测试脚本已创建
- ⚠️  语音工具未安装（环境限制）

**结论**：项目已成功在当前环境中配置完成！如果安装了语音工具，就可以正常使用语音提醒功能。

## 🎨 项目优势总结

1. **零干扰**：通过 hooks 机制，无需修改 Claude Code 本身
2. **容错性强**：即使语音工具未安装，也不会影响 Claude Code 运行
3. **灵活扩展**：可以轻松添加其他通知方式（桌面通知、声音提示等）
4. **多项目支持**：自动识别项目名，精准通知
5. **跨平台**：Windows、macOS、Linux 都有对应实现
