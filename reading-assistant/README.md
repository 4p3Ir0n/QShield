# Reading Assistant

A lightweight, **transparent** desktop overlay for reading your own notes
discreetly — with an optional AI helper that can summarize or answer
questions about the note in front of you.

It is built with [Electron](https://www.electronjs.org/) so it can do things
a browser tab cannot: sit on top of other windows, render as translucent
glass, exclude itself from screen recordings, and stay out of the taskbar.

---

## Features

| Requirement | How it's implemented |
| --- | --- |
| **See the apps behind it** | A frameless, `transparent: true` window with a frosted-glass (`backdrop-filter: blur`) panel. Opacity is adjustable from 20%–100%. |
| **Invisible during meetings / screen-share** | `win.setContentProtection(true)` — the OS compositor omits the window from screen captures and shared screens (Windows `WDA_EXCLUDEFROMCAPTURE`, macOS `NSWindowSharingNone`). You still see it locally; the meeting does not. |
| **Not shown in the taskbar / dock / app-switcher** | `skipTaskbar: true`, `app.dock.hide()` on macOS, and `setVisibleOnAllWorkspaces`. |
| **Reads notes** | Loads `.md` / `.txt` files from `notes/` and renders them with a small, safe Markdown renderer. |
| **AI assistant** | Optional Anthropic API integration to summarize or answer questions about the current note. |
| **Stays out of the way** | Always-on-top without stealing focus, draggable header, and a click-through mode so the mouse passes to the app behind it. |

---

## Getting started

```bash
cd reading-assistant
npm install
npm start
```

Put your notes (`.md` or `.txt`) into the `notes/` folder — they appear in
the dropdown automatically.

To enable the AI features, open **Settings** (the gear icon) and paste an
Anthropic API key. It is stored locally in Electron's `userData/config.json`
and is never committed (see `.gitignore`).

---

## Keyboard shortcuts

These are global — they work even when the overlay is not focused.

| Shortcut | Action |
| --- | --- |
| `Ctrl/Cmd + Shift + Space` | Hide / show the overlay instantly |
| `Ctrl/Cmd + Shift + X` | Toggle click-through (mouse passes to apps behind) |
| `Ctrl/Cmd + Shift + H` | Toggle screen-share stealth |
| `Ctrl/Cmd + Shift + ↑ / ↓` | Raise / lower opacity |

---

## An honest note on "hidden from Task Manager"

The overlay is deliberately kept out of the **taskbar, dock, and
app-switcher**, and it is excluded from **screen recordings / screen shares**.

It does **not** hide its process from the operating system's **Task Manager /
Activity Monitor**, and this tool intentionally will not do that. Truly
concealing a running process from the OS process list requires rootkit-style
techniques (API hooking, kernel drivers) that are indistinguishable from
malware, break on every OS update, and would get the app flagged by security
software. If you open Task Manager you will still see an Electron process —
that is by design.

Please also use the screen-share-invisibility feature responsibly and in line
with the policies of any exam, interview, or meeting you take part in.

---

## Project layout

```
reading-assistant/
├── main.js              # Electron main process: window, stealth, shortcuts, AI call
├── preload.js           # Safe IPC bridge (contextIsolation)
├── renderer/
│   ├── index.html       # Overlay UI
│   ├── styles.css        # Translucent glass styling
│   └── renderer.js      # Note loading, Markdown render, AI ask, settings
├── notes/               # Your notes live here (.md / .txt)
└── package.json
```

## Requirements

- Node.js 18+
- Screen-capture exclusion works on Windows 10 (2004+) and macOS. On Linux it
  degrades gracefully (the flag is a no-op on most compositors).
