# Qwen Dictate

Windows 本地中英听写工具，独立运行，无需 OpenWhispr 或 API Key。

## 启动

准备 Windows 11 x64、Python 3.13 x64（含 Tk，加入 PATH）、Git、支持 BF16 的 NVIDIA 显卡和兼容 CUDA 13 的驱动。已在 RTX 4090 上运行。建议预留 15 GB 磁盘空间。

~~~powershell
git clone https://github.com/tianyu-z/qwen-dictate.git
cd qwen-dictate
.\Dictate.cmd
~~~

首次启动联网安装 PyTorch 和依赖，下载约 4 GB 的 [Qwen3-ASR-1.7B](https://huggingface.co/Qwen/Qwen3-ASR-1.7B-hf)。之后双击 Dictate.cmd 即可离线启动。下载中断可重新运行。请只开一个实例。

## 使用

把光标放在输入框，按住 F8 说话，松开后等待识别。浮窗显示音量、时长和识别状态。使用 Windows 默认麦克风，单次最长两分钟。结果覆盖剪贴板，若前台窗口发生变化则手动粘贴。关闭控制台退出。

程序自动增强低音量、按停顿分段，模型负责识别和标点。cleanup.py 用规则去掉部分口头禅和重复词，可能误删，不处理语义改口。

可选本地接口：POST http://127.0.0.1:18763/v1/audio/transcriptions，使用 multipart 文件字段 file。接口解码需要 PATH 中的 ffmpeg，F8 听写不需要。

更新前退出程序，在仓库目录运行 git pull --ff-only。环境损坏时将 .venv 改名再启动，模型损坏时将 model 改名再启动。
