from pathlib import Path
import hashlib
import os
import urllib.request

if os.getenv("DICTATE_ENGINE", "tiny") == "tiny":
    base = "https://huggingface.co/TelegramMessenger/TinyASR/resolve/0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239/models/"
    wasm = "https://raw.githubusercontent.com/dkaraush/tinyasr/c2e03f26442ab2e4b9e14c3919a85eede2f86d84/web/tinyasr.wasm"
    Path("model").mkdir(exist_ok=True)
    for url, digest in [
        (wasm, "feaf674f85b66ff80243397f3c10f103d5eef92ffae277490601ea45af2eb0e7"),
        (base+"zh.tzf.gz", "533cd1ccf30fc6f4e0308dfa81f80f0323bacc51a927c1850a24e7a8e176bb59"),
        (base+"silero_vad.onnx.gz", "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"),
    ]:
        dest = Path("model") / url.rsplit("/", 1)[1]
        if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == digest:
            continue
        print("Downloading", dest, flush=True)
        temp = dest.with_suffix(".part")
        urllib.request.urlretrieve(url, temp)
        if hashlib.sha256(temp.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum failed: {dest}")
        temp.replace(dest)
    raise SystemExit

if os.getenv("DICTATE_ENGINE") != "qwen":
    raise ValueError("DICTATE_ENGINE must be tiny or qwen")
revision = "bcd2b5b7f32b480ab5790554cfa8347f246a14f3"
folder = Path("model")
files = ["chat_template.jinja", "config.json", "generation_config.json",
         "model.safetensors", "processor_config.json", "tokenizer.json", "tokenizer_config.json"]
marker = folder / revision
if not marker.exists() or not all((folder / name).is_file() for name in files):
    from huggingface_hub import snapshot_download
    snapshot_download("Qwen/Qwen3-ASR-1.7B-hf", revision=revision,
                      local_dir=folder, allow_patterns=files)
    marker.touch()
