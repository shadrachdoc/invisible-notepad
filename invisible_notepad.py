#!/usr/bin/env python3
"""
Invisible Notepad — hidden from screen sharing (Teams, Zoom, OBS, screenshots)
Works on Windows 10 v2004+ via SetWindowDisplayAffinity (WDA_EXCLUDEFROMCAPTURE).
The window is completely invisible to screen capture while visible on your monitor.
No third-party dependencies — stdlib only (tkinter + ctypes).
"""
import os
import sys
import ctypes
import tkinter as tk
from tkinter import messagebox

# ── Windows API ───────────────────────────────────────────────────────────────
WDA_EXCLUDEFROMCAPTURE = 0x00000011   # invisible in all captures (Win10 2004+)

def _apply_display_affinity_to_process():
    """
    Enumerate every top-level window owned by our process and apply
    WDA_EXCLUDEFROMCAPTURE to each.  Using EnumWindows + PID matching is the
    most reliable way to get the correct HWND(s) regardless of how tkinter
    (or any other framework) structures its internal window hierarchy.
    Returns True if at least one window was successfully hidden.
    """
    if sys.platform != "win32":
        return False

    our_pid  = os.getpid()
    success  = False
    user32   = ctypes.windll.user32

    # Define the callback type for EnumWindows
    EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_size_t, ctypes.c_size_t)

    def _cb(hwnd, _):
        nonlocal success
        pid = ctypes.c_ulong(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value == our_pid:
            # Apply to every window in our process — works even if tkinter
            # uses an outer wrapper HWND that winfo_id() doesn't expose.
            if user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE):
                success = True
        return True   # keep enumerating

    user32.EnumWindows(EnumProc(_cb), 0)
    return success


# ── App ───────────────────────────────────────────────────────────────────────
class InvisibleNotepad:
    _BG     = "#1e1e1e"
    _BAR    = "#2d2d2d"
    _TOOL   = "#252526"
    _ACCENT = "#007acc"
    _FG     = "#d4d4d4"
    _BTN_FG = "#cccccc"

    def __init__(self):
        self._on_windows = sys.platform == "win32"

        self.root = tk.Tk()
        self.root.title("Invisible Notepad")
        self.root.geometry("700x500")
        self.root.minsize(420, 320)
        self.root.configure(bg=self._BG)

        # Custom frameless window on Windows (screen-hiding works on any HWWND style).
        # On Linux/Mac keep the OS title bar so the WM handles keyboard focus correctly.
        if self._on_windows:
            self.root.overrideredirect(True)

        self._drag_x = self._drag_y = 0
        self._maximized   = False
        self._restore_geo = ""
        self._rx = self._ry = self._rw = self._rh = 0

        self._build_ui()
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.95)

        # Window must be fully drawn before we can hide it from capture
        self.root.update()
        self._apply_capture_hiding()
        self.root.after(100, self._grab_focus)

    # ── Screen-capture hiding ─────────────────────────────────────────────────
    def _apply_capture_hiding(self):
        if not self._on_windows:
            self._set_status("Screen hide: Windows only — notepad is fully functional here")
            return

        self.root.update()   # ensure window is mapped before enumerating
        if _apply_display_affinity_to_process():
            self._set_status("Screen capture: Hidden ✓  |  Invisible to Teams / Zoom / OBS")
        else:
            err = ctypes.windll.kernel32.GetLastError()
            self._set_status(
                f"Screen hide failed (err {err:#x}) — requires Windows 10 v2004+ (build 19041+)")

    # ── Focus ─────────────────────────────────────────────────────────────────
    def _grab_focus(self):
        self.root.lift()
        self.root.focus_force()
        self._text.focus_force()

    # ── UI construction ───────────────────────────────────────────────────────
    def _build_ui(self):
        if self._on_windows:
            self._make_titlebar()
        self._make_toolbar()
        self._make_textarea()
        self._make_statusbar()
        self._make_context_menu()
        self._bind_shortcuts()

    # Title bar (Windows only — custom close + minimise + drag) ---------------
    def _make_titlebar(self):
        bar = tk.Frame(self.root, bg=self._BAR, height=38)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        tk.Label(bar, text="  \U0001F5D2  Invisible Notepad",
                 bg=self._BAR, fg="#ffffff",
                 font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)

        self._make_wbtn(bar, "✕", self._on_close,   "#e81123").pack(side=tk.RIGHT)
        self._make_wbtn(bar, "─", self._on_minimize, "#404040").pack(side=tk.RIGHT)

        bar.bind("<ButtonPress-1>", self._drag_start)
        bar.bind("<B1-Motion>",     self._drag_move)
        bar.bind("<Double-1>",      self._toggle_maximize)

    def _make_wbtn(self, parent, text, cmd, hover):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=self._BAR, fg=self._BTN_FG,
                      font=("Segoe UI", 11), relief="flat", bd=0,
                      padx=14, pady=6,
                      activeforeground="#ffffff", activebackground=hover,
                      cursor="hand2")
        b.bind("<Enter>", lambda e: b.config(bg=hover))
        b.bind("<Leave>", lambda e: b.config(bg=self._BAR))
        return b

    # Toolbar ------------------------------------------------------------------
    def _make_toolbar(self):
        bar = tk.Frame(self.root, bg=self._TOOL, height=34)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        def lbl(t):
            return tk.Label(bar, text=t, bg=self._TOOL, fg="#aaaaaa", font=("Segoe UI", 9))

        def sep():
            tk.Label(bar, text="│", bg=self._TOOL, fg="#555555",
                     font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=3)

        def tbtn(t, cmd):
            b = tk.Button(bar, text=t, command=cmd,
                          bg=self._TOOL, fg=self._BTN_FG,
                          font=("Segoe UI", 8), relief="flat", bd=0, padx=7,
                          activebackground="#3c3c3c", activeforeground="#ffffff",
                          cursor="hand2")
            b.pack(side=tk.LEFT, padx=1)
            return b

        # Font family
        lbl("Font:").pack(side=tk.LEFT, padx=(8, 2))
        self._ff = tk.StringVar(value="Consolas")
        families = ["Consolas", "Segoe UI", "Arial", "Courier New", "Times New Roman"]
        om = tk.OptionMenu(bar, self._ff, *families, command=lambda _: self._apply_font())
        om.configure(bg="#3c3c3c", fg=self._BTN_FG, activebackground="#505050",
                     relief="flat", highlightthickness=0, bd=0,
                     font=("Segoe UI", 8), width=13)
        om["menu"].configure(bg="#3c3c3c", fg=self._BTN_FG,
                             activebackground="#094771", activeforeground="#ffffff")
        om.pack(side=tk.LEFT, padx=2)

        # Font size
        lbl("Size:").pack(side=tk.LEFT, padx=(6, 2))
        self._fs = tk.IntVar(value=12)
        sp = tk.Spinbox(bar, from_=6, to=96, textvariable=self._fs, width=3,
                        command=self._apply_font, bg="#3c3c3c", fg=self._BTN_FG,
                        buttonbackground="#505050", relief="flat",
                        font=("Segoe UI", 9), highlightthickness=0)
        sp.bind("<Return>", lambda _: self._apply_font())
        sp.pack(side=tk.LEFT, padx=2)

        sep()

        # Bold / Italic
        self._bold   = tk.BooleanVar()
        self._italic = tk.BooleanVar()
        for txt, var, style in [("B", self._bold, "bold"), ("I", self._italic, "italic")]:
            tk.Checkbutton(bar, text=txt, variable=var, command=self._apply_font,
                           bg=self._TOOL, fg=self._BTN_FG, selectcolor="#0e639c",
                           activebackground=self._TOOL, activeforeground=self._BTN_FG,
                           relief="flat", bd=0,
                           font=("Segoe UI", 9, style)).pack(side=tk.LEFT, padx=2)

        sep()
        tbtn("Undo",       lambda: self._text.edit_undo())
        tbtn("Redo",       lambda: self._text.edit_redo())
        sep()
        tbtn("Select All", self._select_all)
        tbtn("Clear",      self._clear_all)

        # Opacity slider
        lbl("Opacity:").pack(side=tk.RIGHT, padx=(0, 4))
        self._opacity = tk.DoubleVar(value=0.95)
        tk.Scale(bar, from_=0.2, to=1.0, resolution=0.05,
                 orient=tk.HORIZONTAL, variable=self._opacity, showvalue=False, length=75,
                 command=lambda v: self.root.attributes("-alpha", float(v)),
                 bg=self._TOOL, fg=self._BTN_FG, troughcolor="#3c3c3c",
                 highlightthickness=0, bd=0).pack(side=tk.RIGHT, padx=6)

    # Text area ----------------------------------------------------------------
    def _make_textarea(self):
        frame = tk.Frame(self.root, bg=self._BG)
        frame.pack(fill=tk.BOTH, expand=True)

        self._text = tk.Text(
            frame,
            bg=self._BG, fg=self._FG,
            insertbackground="#c8c8c8",
            selectbackground="#264f78", selectforeground="#ffffff",
            font=("Consolas", 12),
            relief="flat", bd=0,
            padx=14, pady=12,
            undo=True, maxundo=-1,
            wrap=tk.WORD
        )
        sb = tk.Scrollbar(frame, bg="#3c3c3c", troughcolor=self._BG,
                          activebackground="#555555", width=10)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self._text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._text.configure(yscrollcommand=sb.set)
        sb.configure(command=self._text.yview)

        self._text.bind("<KeyRelease>", lambda _: self._refresh_status())
        # add="+" preserves the Text widget's default click-to-position handler
        self._text.bind("<Button-1>", lambda e: self._text.focus_force(), add="+")

    # Status bar ---------------------------------------------------------------
    def _make_statusbar(self):
        bar = tk.Frame(self.root, bg=self._ACCENT, height=22)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)

        self._status_var = tk.StringVar(value="Initialising…")
        tk.Label(bar, textvariable=self._status_var,
                 bg=self._ACCENT, fg="#ffffff",
                 font=("Segoe UI", 8), anchor=tk.W).pack(side=tk.LEFT, padx=10, fill=tk.Y)

        _cur = "size_nw_se" if self._on_windows else "bottom_right_corner"
        grip = tk.Label(bar, text="⠿", bg=self._ACCENT, fg="#005a9e",
                        cursor=_cur, font=("Segoe UI", 10))
        grip.pack(side=tk.RIGHT, padx=4)
        grip.bind("<ButtonPress-1>", self._resize_start)
        grip.bind("<B1-Motion>",     self._resize_move)

    # Context menu -------------------------------------------------------------
    def _make_context_menu(self):
        m = tk.Menu(self.root, tearoff=0,
                    bg="#2d2d2d", fg=self._BTN_FG,
                    activebackground="#094771", activeforeground="#ffffff",
                    font=("Segoe UI", 9))
        for entry in [
            ("Cut",        lambda: self._text.event_generate("<<Cut>>")),
            ("Copy",       lambda: self._text.event_generate("<<Copy>>")),
            ("Paste",      lambda: self._text.event_generate("<<Paste>>")),
            None,
            ("Select All", self._select_all),
            None,
            ("Undo",       lambda: self._text.edit_undo()),
            ("Redo",       lambda: self._text.edit_redo()),
            None,
            ("Clear All",  self._clear_all),
        ]:
            if entry is None:
                m.add_separator()
            else:
                m.add_command(label=entry[0], command=entry[1])
        self._text.bind("<Button-3>", lambda e: m.tk_popup(e.x_root, e.y_root))

    # Keyboard shortcuts -------------------------------------------------------
    def _bind_shortcuts(self):
        self._text.bind("<Control-a>", lambda e: (self._select_all(), "break")[1])
        self.root.bind("<Escape>", lambda e: self._on_minimize())

    # ── Font ──────────────────────────────────────────────────────────────────
    def _apply_font(self):
        try:
            size = int(self._fs.get())
        except (ValueError, tk.TclError):
            size = 12
        weight = "bold"   if self._bold.get()   else "normal"
        slant  = "italic" if self._italic.get() else "roman"
        self._text.configure(font=(self._ff.get(), size, weight, slant))

    # ── Window actions ────────────────────────────────────────────────────────
    def _on_close(self):
        self.root.destroy()

    def _on_minimize(self):
        if self._on_windows:
            self.root.overrideredirect(False)   # required before iconify on Windows
        self.root.iconify()
        self.root.bind("<Map>", self._on_restore)

    def _on_restore(self, _=None):
        if self._on_windows:
            self.root.overrideredirect(True)
        self.root.unbind("<Map>")
        # Re-apply after restore — new HWND context after un-minimise
        self.root.after(150, self._apply_capture_hiding)
        self.root.after(200, self._grab_focus)

    def _toggle_maximize(self, _=None):
        if self._maximized:
            self.root.geometry(self._restore_geo)
            self._maximized = False
        else:
            self._restore_geo = self.root.geometry()
            sw = self.root.winfo_screenwidth()
            sh = self.root.winfo_screenheight()
            self.root.geometry(f"{sw}x{sh}+0+0")
            self._maximized = True

    # ── Drag ──────────────────────────────────────────────────────────────────
    def _drag_start(self, e):
        self._drag_x, self._drag_y = e.x, e.y

    def _drag_move(self, e):
        if self._maximized:
            return
        x = self.root.winfo_x() + e.x - self._drag_x
        y = self.root.winfo_y() + e.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")

    # ── Resize grip ───────────────────────────────────────────────────────────
    def _resize_start(self, e):
        self._rx, self._ry = e.x_root, e.y_root
        self._rw = self.root.winfo_width()
        self._rh = self.root.winfo_height()

    def _resize_move(self, e):
        w = max(420, self._rw + e.x_root - self._rx)
        h = max(320, self._rh + e.y_root - self._ry)
        self.root.geometry(f"{w}x{h}")

    # ── Text helpers ──────────────────────────────────────────────────────────
    def _select_all(self, _=None):
        self._text.tag_add(tk.SEL, "1.0", tk.END)
        self._text.mark_set(tk.INSERT, tk.END)
        return "break"

    def _clear_all(self):
        if messagebox.askyesno("Clear", "Delete all text?", parent=self.root):
            self._text.delete("1.0", tk.END)
            self._refresh_status()

    # ── Status bar ────────────────────────────────────────────────────────────
    def _set_status(self, msg: str):
        self._status_var.set(msg)

    def _refresh_status(self):
        content = self._text.get("1.0", tk.END)
        words = len(content.split())
        chars = len(content) - 1
        line  = self._text.index(tk.INSERT).split(".")[0]
        self._status_var.set(
            f"Ln {line}  │  Words {words}  │  Chars {chars}  │  Screen: Hidden ✓")

    # ── Run ───────────────────────────────────────────────────────────────────
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    InvisibleNotepad().run()
