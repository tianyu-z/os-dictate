from pathlib import Path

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
