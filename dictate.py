import os, subprocess, threading, time, sys
import numpy as np
import sounddevice as sd
from cleanup import clean
import uvicorn
from fastapi import FastAPI, UploadFile, HTTPException

engine = os.getenv("DICTATE_ENGINE", "tiny")
if engine == "tiny":
    from tiny_engine import TinyASR
    model_id = "tinyasr-zh"
    print("TinyASR 中文 · CPU", flush=True)
    tiny = TinyASR()
elif engine == "qwen":
    import torch
    from transformers import AutoProcessor, AutoModelForMultimodalLM
    model_id = "qwen3-asr-1.7b"
    p = AutoProcessor.from_pretrained("model", local_files_only=True)
    device = os.getenv("DICTATE_DEVICE") or ("cuda" if torch.cuda.is_available() else
              "mps" if torch.backends.mps.is_available() else "cpu")
    dtype = torch.float32
    if device == "cuda":
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    print("Qwen ·", device, flush=True)
    m = AutoModelForMultimodalLM.from_pretrained("model", dtype=dtype,
        local_files_only=True).to(device).eval()
else:
    raise ValueError("DICTATE_ENGINE must be tiny or qwen")
lock = threading.Lock()

def recognize(x):
    if engine == "tiny":
        peak = np.max(np.abs(x), initial=0)
        if len(x) < 3200 or peak < .0003:
            return ""
        with lock:
            words = tiny.words(x * min(24., .85 / peak))
        return clean("".join(("" if w.get("join") else " ") + w["text"] for w in words).strip())
    peaks = np.abs(x[:len(x)//320*320]).reshape(-1,320).max(axis=1)
    active = np.flatnonzero(peaks > max(.0003, peaks.max(initial=0)*.02))
    cuts = [160*(i+j) for i,j in zip(active,active[1:]) if j-i>=36]
    return clean(" ".join(filter(None, (decode(chunk) for chunk in np.split(x,cuts)))))

def decode(x):
    if len(x)<3200 or np.max(np.abs(x)) < .0003:
        return ""
    x = x * min(24., .85 / np.max(np.abs(x)))
    with lock, torch.inference_mode():
        a = p.apply_transcription_request(audio=x).to(m.device, m.dtype)
        y = m.generate(**a, max_new_tokens=512)[:,a.input_ids.shape[1]:]
        return p.decode(y, return_format="transcription_only")[0].strip()

app = FastAPI()
@app.get("/v1/models")
def models():
    return {"object":"list","data":[{"id":model_id,"object":"model"}]}

@app.post("/v1/audio/transcriptions")
def transcribe(file: UploadFile):
    r = subprocess.run(["ffmpeg","-v","error","-protocol_whitelist","pipe","-i","pipe:0",
        "-t","120","-ac","1","-ar","16000","-f","f32le","pipe:1"],
        input=file.file.read(),capture_output=True,timeout=20)
    if r.returncode:
        raise HTTPException(400,"Invalid audio")
    return {"text":recognize(np.frombuffer(r.stdout,np.float32))}

def listen():
    import tkinter as tk
    from overlay import Overlay
    from concurrent.futures import ThreadPoolExecutor
    root = tk.Tk()
    root.withdraw()
    hud = Overlay(root)
    pool = ThreadPoolExecutor(max_workers=1)
    from desktop import controls
    keys = controls(root)
    def down():
        root.update()
        return keys.down()
    print("按住 F8 说话，松开输入。关闭窗口退出。", flush=True)
    while True:
        time.sleep(.02)
        if not down():
            continue
        target = keys.target()
        try:
            chunks = []
            print("录音中",flush=True)
            with sd.InputStream(samplerate=16000, channels=1, dtype="float32") as mic:
                hud.show("●  录音中   00:00", "#ff9393")
                while down() and len(chunks)<6000:
                    chunks.append(mic.read(320)[0][:,0])
                    if len(chunks)%4 == 0:
                        seconds = len(chunks)//50
                        bars = min(6, round(20*np.sqrt(np.abs(chunks[-1]).max())))
                        meter = "▮"*bars + "·"*(6-bars)
                        hud.show(f"●  录音中   {seconds//60:02}:{seconds%60:02}   {meter}", "#ff9393")
            if len(chunks)<10:
                continue
            result = hud.wait(pool.submit(recognize, np.concatenate(chunks)))
            if result:
                root.clipboard_clear()
                root.clipboard_append(result)
                root.update()
                if target and target == keys.target():
                    keys.paste()
                print("已复制",flush=True)
            else:
                print("未识别到语音")
                hud.show("未识别到语音")
                time.sleep(.7)
        except Exception as e:
            print(e,flush=True)
            hud.show("听写出错", "#ff9393")
            time.sleep(.8)
        finally:
            hud.hide()
        while down():
            time.sleep(.05)

if __name__ == "__main__":
    if "--smoke" in sys.argv:
        from desktop import controls
        from overlay import Overlay, tk
        root = tk.Tk()
        root.withdraw()
        keys = controls(root)
        keys.down()
        keys.target()
        hud = Overlay(root)
        hud.show("录音中")
        assert hud.window.winfo_viewable()
        hud.hide()
        assert not hud.window.winfo_viewable()
        root.clipboard_clear()
        root.clipboard_append("测试 Qwen")
        root.update()
        assert root.clipboard_get() == "测试 Qwen"
        print("Desktop OK", flush=True)
        import soundfile
        samples, rate = soundfile.read("sample.wav", dtype="float32")
        assert rate == 16000
        transcript = recognize(samples)
        print(transcript, flush=True)
        assert "交易" in transcript
        sys.exit()
    print(sd.query_devices(kind="input")["name"], flush=True)
    threading.Thread(target=uvicorn.run,args=(app,),kwargs=dict(host="127.0.0.1",port=18763),daemon=True).start()
    listen()
