# Qwen Dictate

Windows、macOS 和 Linux 本地中英听写工具，独立运行，无需 OpenWhispr 或 API Key。

默认使用 [TinyASR](https://github.com/dkaraush/tinyasr) 中文包，通过 Wasmtime 在本机 CPU 运行官方 WebAssembly 引擎。首次启动下载 [中文权重](https://huggingface.co/TelegramMessenger/TinyASR)（35.5 MiB）、语音检测模型、引擎和 Python 依赖，之后可离线使用。不需要显卡或 PyTorch。按住 F8 录音，松开后整段识别并加标点。中文包能识别部分英文，未启用自动切换语种或实时字幕。

~~~bash
git clone https://github.com/tianyu-z/qwen-dictate.git
cd qwen-dictate
~~~

## macOS 与 Linux

先用 Git 克隆此仓库，进入 qwen-dictate 目录。

### macOS（Apple Silicon）

~~~bash
brew install python-tk@3.13
PYTHON="$(brew --prefix)/bin/python3.13" bash Dictate.command
~~~

系统设置 → 隐私与安全性：为启动程序的终端允许麦克风、输入监控和辅助功能，授权后重启终端。按住 F8（部分键盘用 Fn+F8），松开自动尝试 ⌘V。

### Ubuntu 24.04 桌面

~~~bash
sudo apt install python3-venv python3-tk libportaudio2 xdotool
bash Dictate.command
~~~

X11 下按住 F8，松开自动尝试 Ctrl+V。Wayland 下请启用 XWayland，按住小窗按钮录音，松开后手动粘贴。其他桌面也可用 DICTATE_BUTTON=1 bash Dictate.command 启动按钮模式。

## Windows

准备 Windows 11 x64、Python 3.13 x64（含 Tk，加入 PATH）和 Git。

~~~powershell
git clone https://github.com/tianyu-z/qwen-dictate.git
cd qwen-dictate
.\Dictate.cmd
~~~

也可以双击 Dictate.cmd。下载中断可重新运行。请只开一个实例。

## 可选：切回千问

退出当前实例。Windows PowerShell 设置 `$env:DICTATE_ENGINE="qwen"` 后运行 `.\Dictate.cmd`；Mac 或 Linux 运行 `DICTATE_ENGINE=qwen bash Dictate.command`。首次使用千问需要 PyTorch 和约 4 GB 的 [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B-hf)。恢复默认值可在新终端直接启动。

## 使用

使用系统默认麦克风，单次最长两分钟。浮窗显示音量、时长和识别状态。结果覆盖剪贴板，自动粘贴失败时请手动粘贴。关闭控制台退出。

程序自动增强低音量、按停顿分段，模型负责识别和标点。cleanup.py 用规则去掉部分口头禅和重复词，可能误删，不处理语义改口。

可选本地接口：POST http://127.0.0.1:18763/v1/audio/transcriptions，使用 multipart 文件字段 file。接口解码需要 PATH 中的 ffmpeg，F8 听写不需要。

更新前退出程序，在仓库目录运行 git pull --ff-only。环境损坏时将 .venv 改名再启动，模型损坏时将 model 改名再启动。
