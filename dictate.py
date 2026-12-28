import ctypes, subprocess, threading, time, sys
import numpy as np
import torch
from transformers import AutoProcessor, AutoModelForMultimodalLM
import sounddevice as sd
from cleanup import clean
import uvicorn
from fastapi import FastAPI, UploadFile, HTTPException

print("正在加载千问…", flush=True)
p = AutoProcessor.from_pretrained("model", local_files_only=True)
m = AutoModelForMultimodalLM.from_pretrained("model", dtype=torch.bfloat16,
    local_files_only=True).to("cuda").eval()
lock = threading.Lock()

@torch.inference_mode()
def recognize(x):
    peaks = np.abs(x[:len(x)//320*320]).reshape(-1,320).max(axis=1)
    active = np.flatnonzero(peaks > max(.0003, peaks.max(initial=0)*.02))
    cuts = [160*(i+j) for i,j in zip(active,active[1:]) if j-i>=36]
    return clean(" ".join(filter(None, (decode(chunk) for chunk in np.split(x,cuts)))))

def decode(x):
    if len(x)<3200 or np.max(np.abs(x)) < .0003:
        return ""
    x = x * min(24., .85 / np.max(np.abs(x)))
    with lock:
        a = p.apply_transcription_request(audio=x).to(m.device, m.dtype)
        y = m.generate(**a, max_new_tokens=512)[:,a.input_ids.shape[1]:]
        return p.decode(y, return_format="transcription_only")[0].strip()

app = FastAPI()
@app.get("/v1/models")
def models():
    return {"object":"list","data":[{"id":"qwen3-asr-1.7b","object":"model"}]}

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
    u = ctypes.windll.user32
    down = lambda: u.GetAsyncKeyState(0x77) & 0x8000
    print("按住 F8 说话，松开输入。关闭窗口退出。", flush=True)
    while True:
        time.sleep(.02)
        if not down():
            continue
        target = u.GetForegroundWindow()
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
                if target == u.GetForegroundWindow() and target != ctypes.windll.kernel32.GetConsoleWindow():
                    for k,flag in [(17,0),(86,0),(86,2),(17,2)]:
                        u.keybd_event(k,0,flag,0)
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
    print(sd.query_devices(kind="input")["name"], flush=True)
    threading.Thread(target=uvicorn.run,args=(app,),kwargs=dict(host="127.0.0.1",port=18763),daemon=True).start()
    listen()
