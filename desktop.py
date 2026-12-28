import ctypes
import os
import subprocess
import sys


class Windows:
    def __init__(self):
        self.u = ctypes.windll.user32

    def down(self):
        return self.u.GetAsyncKeyState(0x77) & 0x8000

    def target(self):
        hwnd = self.u.GetForegroundWindow()
        if hwnd != ctypes.windll.kernel32.GetConsoleWindow():
            return hwnd

    def paste(self):
        for k, flag in [(17, 0), (86, 0), (86, 2), (17, 2)]:
            self.u.keybd_event(k, 0, flag, 0)


class Mac:
    def __init__(self):
        import Quartz
        from AppKit import NSWorkspace
        self.q = Quartz
        self.workspace = NSWorkspace.sharedWorkspace()

    def down(self):
        return self.q.CGEventSourceKeyState(1, 100)  # F8

    def target(self):
        app = self.workspace.frontmostApplication()
        if app and app.processIdentifier() != os.getpid():
            return app.processIdentifier()

    def paste(self):
        for pressed in (True, False):
            event = self.q.CGEventCreateKeyboardEvent(None, 9, pressed)
            self.q.CGEventSetFlags(event, self.q.kCGEventFlagMaskCommand)
            self.q.CGEventPost(self.q.kCGHIDEventTap, event)


class X11:
    def __init__(self):
        from Xlib import display, XK
        self.display = display.Display()
        self.byte, self.bit = divmod(self.display.keysym_to_keycode(XK.XK_F8), 8)

    def down(self):
        return self.display.query_keymap()[self.byte] & (1 << self.bit)

    def target(self):
        window = self.display.get_input_focus().focus
        return getattr(window, "id", None)

    def paste(self):
        subprocess.run(["xdotool", "key", "ctrl+v"], check=True)


class Button:
    held = False

    def __init__(self, root):
        import tkinter as tk
        root.title("Qwen Dictate")
        root.attributes("-topmost", True)
        button = tk.Button(root, text="按住说话 · 松开复制", padx=16, pady=10)
        button.pack()
        button.bind("<ButtonPress-1>", lambda e: setattr(self, "held", True))
        button.bind("<ButtonRelease-1>", lambda e: setattr(self, "held", False))
        root.protocol("WM_DELETE_WINDOW", sys.exit)
        root.deiconify()

    def down(self):
        return self.held

    def target(self):
        return None


def controls(root):
    if os.getenv("DICTATE_BUTTON") == "1" or os.getenv("WAYLAND_DISPLAY") or os.getenv("XDG_SESSION_TYPE") == "wayland":
        return Button(root)
    if sys.platform == "win32":
        return Windows()
    return Mac() if sys.platform == "darwin" else X11()
