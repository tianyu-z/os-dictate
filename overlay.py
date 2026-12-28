import ctypes
import time
import tkinter as tk


class Overlay:
    def __init__(self, root):
        self.root = root
        w = tk.Toplevel(root)
        w.withdraw()
        w.overrideredirect(True)
        w.attributes("-topmost", True, "-alpha", .88)
        self.label = tk.Label(w, bg="#17191f", fg="white",
                              font=("Microsoft YaHei UI", -15, "bold"))
        self.label.pack(fill="both", expand=True)
        w.geometry(f"204x46+{(w.winfo_screenwidth()-204)//2}+{w.winfo_screenheight()-130}")
        root.update_idletasks()
        self.u = ctypes.windll.user32
        self.handle = self.u.GetParent(w.winfo_id())
        # WS_EX_NOACTIVATE, TOOLWINDOW and TRANSPARENT keep input in the editor.
        flags = self.u.GetWindowLongW(self.handle, -20)
        self.u.SetWindowLongW(self.handle, -20, flags | 0x080000a0)
        self.window = w

    def show(self, text, color="#91deff"):
        self.label.configure(text=text, fg=color)
        self.root.update_idletasks()
        self.u.ShowWindow(self.handle, 4)
        self.root.update()

    def hide(self):
        self.u.ShowWindow(self.handle, 0)
        self.root.update()

    def wait(self, future):
        n = 0
        while not future.done():
            self.show("识别中" + "·" * (1 + n//3 % 3))
            time.sleep(.05)
            n += 1
        return future.result()
