# Qwen Dictate

Windows、macOS 和 Linux 本地中英听写工具，独立运行，无需 OpenWhispr 或 API Key。

[跨平台测试记录](https://github.com/tianyu-z/qwen-dictate/actions/runs/52229187168)：macOS 15 使用 MPS、Ubuntu 24.04 使用 CPU 完成官方中文样音转写。可在 Actions → Desktop smoke 手动复测浮窗、剪贴板和模型推理。测试不模拟真实麦克风授权或向其他应用粘贴。

~~~bash
git clone https://github.com/tianyu-z/qwen-dictate.git
cd qwen-dictate
~~~

## macOS 与 Linux

先用 Git 克隆此仓库，进入 qwen-dictate 目录。首次启动需要联网下载依赖和约 4 GB 的模型。建议 16 GB 以上内存。

### macOS（Apple Silicon）

~~~bash
brew install python-tk@3.13
PYTHON="$(brew --prefix)/bin/python3.13" bash Dictate.command
~~~

系统设置 → 隐私与安全性：为启动程序的终端允许麦克风、输入监控和辅助功能，授权后重启终端。按住 F8（部分键盘用 Fn+F8），松开自动尝试 ⌘V。默认优先 MPS，遇到不兼容算子可用 DICTATE_DEVICE=cpu bash Dictate.command。

### Ubuntu 24.04 桌面

~~~bash
sudo apt install python3-venv python3-tk libportaudio2 xdotool
bash Dictate.command
~~~

X11 下按住 F8，松开自动尝试 Ctrl+V。Wayland 下请启用 XWayland，按住小窗按钮录音，松开后手动粘贴。其他桌面也可用 DICTATE_BUTTON=1 bash Dictate.command 启动按钮模式。首次安装检测到 nvidia-smi 时默认选择 CUDA 13，可用 TORCH_INDEX=cpu 强制安装 CPU 版。

## Windows

准备 Windows 11 x64、Python 3.13 x64（含 Tk，加入 PATH）、Git、支持 BF16 的 NVIDIA 显卡和兼容 CUDA 13 的驱动。已在 RTX 4090 上运行。建议预留 15 GB 磁盘空间。

~~~powershell
git clone https://github.com/tianyu-z/qwen-dictate.git
cd qwen-dictate
.\Dictate.cmd
~~~

首次启动联网安装 PyTorch 和依赖，下载约 4 GB 的 [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B-hf)。之后双击 Dictate.cmd 即可离线启动。下载中断可重新运行。请只开一个实例。

## 使用

使用系统默认麦克风，单次最长两分钟。浮窗显示音量、时长和识别状态。结果覆盖剪贴板，自动粘贴失败时请手动粘贴。关闭控制台退出。

程序自动增强低音量、按停顿分段，模型负责识别和标点。cleanup.py 用规则去掉部分口头禅和重复词，可能误删，不处理语义改口。

可选本地接口：POST http://127.0.0.1:18763/v1/audio/transcriptions，使用 multipart 文件字段 file。接口解码需要 PATH 中的 ffmpeg，F8 听写不需要。

更新前退出程序，在仓库目录运行 git pull --ff-only。环境损坏时将 .venv 改名再启动，模型损坏时将 model 改名再启动。
