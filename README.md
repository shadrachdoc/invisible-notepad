# 🗒 Invisible Notepad

A lightweight Python notepad that is **completely invisible during screen sharing** — in Microsoft Teams, Zoom, Google Meet, OBS, and Windows Snipping Tool — while remaining fully visible on your own monitor.

Inspired by tools like Parakeet AI. No subscriptions, no installs, just one Python file.

---

## How It Works

On Windows, the app calls the native Win32 API:

```
SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
```

This flag (`0x11`) tells the Windows Display Driver to exclude the window from all screen capture pipelines. The window appears **transparent/invisible** to anyone watching your shared screen, while you see it normally on your physical display.

The correct window handle (HWND) is found by enumerating all top-level windows belonging to the process via `EnumWindows`, which is more reliable than `winfo_id()` alone.

---

## Requirements

| Item | Requirement |
|------|------------|
| Python | 3.8 or newer |
| OS (screen-hide) | Windows 10 version 2004 (build 19041) or later |
| OS (notepad only) | Windows / Linux / macOS |
| Dependencies | **None** — stdlib only (`tkinter`, `ctypes`) |

> On Linux and macOS the notepad opens and works normally but the screen-capture hiding feature is inactive (it uses a Windows-only API).

---

## Installation

No pip install needed. Just download the single file:

```
invisible_notepad.py
```

---

## How to Run

### Windows
```cmd
python invisible_notepad.py
```
or double-click the file if Python is associated with `.py` files.

### Linux
```bash
python3 invisible_notepad.py
```

> **Linux note:** If you get `No module named tkinter`, install it with:
> ```bash
> sudo apt install python3-tk      # Debian / Ubuntu
> sudo dnf install python3-tkinter # Fedora
> ```

---

## Features

### Screen Privacy
| Feature | Detail |
|---------|--------|
| **Invisible in Teams** | Window not captured during screen share |
| **Invisible in Zoom** | Same — uses the same Windows capture pipeline |
| **Invisible in OBS** | Window excluded from all capture sources |
| **Invisible in Snipping Tool / PrintScreen** | Appears transparent in screenshots |
| **Re-applies after minimize/restore** | Hiding persists across window state changes |

### Text Editing
| Feature | Shortcut / Location |
|---------|-------------------|
| Type and delete text | Click inside and type |
| Undo | `Ctrl + Z` or toolbar button |
| Redo | `Ctrl + Y` or toolbar button |
| Cut / Copy / Paste | `Ctrl + X / C / V` |
| Select All | `Ctrl + A` or toolbar button |
| Clear all text | Toolbar → **Clear** (asks for confirmation) |
| Right-click menu | Cut, Copy, Paste, Select All, Undo, Redo, Clear All |

### Window Controls
| Feature | How to use |
|---------|-----------|
| **Close** | Click `✕` button (top-right) |
| **Minimise** | Click `─` button or press `Escape` |
| **Move window** | Drag the title bar |
| **Resize window** | Drag the `⠿` grip (bottom-right corner) |
| **Maximise / Restore** | Double-click the title bar |

### Appearance
| Feature | Location |
|---------|---------|
| Font family | Toolbar dropdown (Consolas, Arial, Courier New, etc.) |
| Font size | Toolbar spinner (6 – 96 pt) |
| Bold / Italic | Toolbar checkboxes |
| Window opacity | Toolbar slider (20% – 100%) |
| Dark theme | Always on — easy on the eyes during long calls |

---

## Status Bar

The blue bar at the bottom shows live feedback:

```
Ln 3  │  Words 42  │  Chars 215  │  Screen: Hidden ✓
```

On startup it will show one of:
- `Screen capture: Hidden ✓  |  Invisible to Teams / Zoom / OBS` — working correctly
- `Screen hide failed (err 0x…) — requires Windows 10 v2004+ (build 19041+)` — OS too old
- `Screen hide: Windows only — notepad is fully functional here` — running on Linux/macOS

---

## File Structure

```
invisible_notepad.py   ← entire app, single file, no dependencies
requirements.txt       ← documents stdlib-only requirements
README.md              ← this file
```

---

## Troubleshooting

**Window is still visible in Teams**
- Confirm the status bar shows `Screen capture: Hidden ✓`
- Make sure you are on Windows 10 version 2004 (build 19041) or later
  - Check: `Settings → System → About → OS Build`
- Try running as Administrator (right-click → Run as administrator)

**Cannot type in the notepad**
- Click once inside the dark text area to focus it
- On Linux, the window manager handles focus — clicking in the text area should always work

**`No module named tkinter` on Linux**
```bash
sudo apt install python3-tk
```

**App crashes on startup**
- Make sure Python 3.8+ is installed: `python --version`
- Run from terminal to see the error message

---

## Privacy Note

This tool only uses local Windows APIs. It does not send any data over the network. Your notes never leave your machine.
