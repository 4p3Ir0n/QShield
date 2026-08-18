'use strict';

const {
  app,
  BrowserWindow,
  globalShortcut,
  ipcMain,
  screen,
  dialog,
} = require('electron');
const fs = require('fs');
const path = require('path');
const https = require('https');

// ---------------------------------------------------------------------------
// Configuration
// ---------------------------------------------------------------------------
const CONFIG_PATH = path.join(app.getPath('userData'), 'config.json');
const NOTES_DIR = path.join(__dirname, 'notes');

const DEFAULT_CONFIG = {
  opacity: 0.85, // window-level opacity (0.2 - 1.0)
  stealth: true, // exclude window from screen capture / recordings
  anthropicApiKey: '', // optional: enables the AI summarize/ask features
  anthropicModel: 'claude-sonnet-5',
};

function loadConfig() {
  try {
    const raw = fs.readFileSync(CONFIG_PATH, 'utf8');
    return { ...DEFAULT_CONFIG, ...JSON.parse(raw) };
  } catch {
    return { ...DEFAULT_CONFIG };
  }
}

function saveConfig(cfg) {
  try {
    fs.writeFileSync(CONFIG_PATH, JSON.stringify(cfg, null, 2), 'utf8');
  } catch (err) {
    console.error('Failed to save config:', err.message);
  }
}

let config = loadConfig();
let win = null;
let clickThrough = false;

// ---------------------------------------------------------------------------
// Window creation
// ---------------------------------------------------------------------------
function createWindow() {
  const { workAreaSize } = screen.getPrimaryDisplay();

  win = new BrowserWindow({
    width: 480,
    height: Math.min(720, workAreaSize.height - 80),
    x: workAreaSize.width - 480 - 24,
    y: 40,
    // --- Transparency: the window has no opaque chrome, so whatever sits
    //     behind it stays visible. ---
    transparent: true,
    frame: false,
    hasShadow: false,
    // --- Stay above normal windows without stealing focus from the app the
    //     user is actually reading against. ---
    alwaysOnTop: true,
    // --- Keep it out of the OS taskbar / dock and out of the app switcher. ---
    skipTaskbar: true,
    resizable: true,
    minimizable: false,
    maximizable: false,
    fullscreenable: false,
    // On macOS, do not show a window title/traffic-lights bar.
    titleBarStyle: 'hidden',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
    },
  });

  // Float above full-screen apps (e.g. a full-screen meeting window) too.
  win.setAlwaysOnTop(true, 'screen-saver');
  win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true });

  win.setOpacity(config.opacity);
  applyStealth(config.stealth);

  win.loadFile(path.join(__dirname, 'renderer', 'index.html'));

  win.on('closed', () => {
    win = null;
  });
}

// ---------------------------------------------------------------------------
// Stealth: exclude the window from screen capture and screen recording.
//
// setContentProtection(true) makes the OS compositor omit this window from
// screen captures and shared screens. On Windows this maps to
// WDA_EXCLUDEFROMCAPTURE and on macOS to NSWindowSharingNone, so during a
// meeting screen-share the overlay is invisible to everyone else while the
// user still sees it locally.
//
// NOTE: This hides the window from *screen capture*. It does NOT and cannot
// hide the process from the OS Task Manager / Activity Monitor -- doing that
// would require rootkit-style techniques, which this tool deliberately does
// not do. See README for the honest boundary. `skipTaskbar` above removes it
// from the visible taskbar, which is the legitimate, supported behavior.
// ---------------------------------------------------------------------------
function applyStealth(enabled) {
  if (!win) return;
  win.setContentProtection(!!enabled);
  config.stealth = !!enabled;
}

// ---------------------------------------------------------------------------
// Notes
// ---------------------------------------------------------------------------
function listNotes() {
  try {
    return fs
      .readdirSync(NOTES_DIR)
      .filter((f) => /\.(md|txt|markdown)$/i.test(f))
      .sort();
  } catch {
    return [];
  }
}

function readNote(name) {
  // Guard against path traversal -- only read files directly inside NOTES_DIR.
  const safe = path.basename(name);
  const full = path.join(NOTES_DIR, safe);
  if (!full.startsWith(NOTES_DIR)) throw new Error('Invalid note path');
  return fs.readFileSync(full, 'utf8');
}

// ---------------------------------------------------------------------------
// AI helper: ask Claude to summarize or answer a question about a note.
// Optional -- only active when an API key is configured.
// ---------------------------------------------------------------------------
function callAnthropic(noteText, userPrompt) {
  return new Promise((resolve, reject) => {
    if (!config.anthropicApiKey) {
      reject(new Error('No API key set. Open settings (gear) to add one.'));
      return;
    }

    const system =
      'You are a concise reading assistant. The user is quickly reviewing ' +
      'their own notes. Answer briefly and directly, using short bullet ' +
      'points where helpful.';

    const body = JSON.stringify({
      model: config.anthropicModel || DEFAULT_CONFIG.anthropicModel,
      max_tokens: 1024,
      system,
      messages: [
        {
          role: 'user',
          content:
            `NOTE:\n"""${noteText}"""\n\nREQUEST: ${userPrompt}`,
        },
      ],
    });

    const req = https.request(
      {
        hostname: 'api.anthropic.com',
        path: '/v1/messages',
        method: 'POST',
        headers: {
          'content-type': 'application/json',
          'x-api-key': config.anthropicApiKey,
          'anthropic-version': '2023-06-01',
          'content-length': Buffer.byteLength(body),
        },
      },
      (res) => {
        let data = '';
        res.on('data', (chunk) => (data += chunk));
        res.on('end', () => {
          try {
            const parsed = JSON.parse(data);
            if (parsed.error) {
              reject(new Error(parsed.error.message || 'API error'));
              return;
            }
            const text = (parsed.content || [])
              .filter((b) => b.type === 'text')
              .map((b) => b.text)
              .join('\n')
              .trim();
            resolve(text || '(empty response)');
          } catch (err) {
            reject(new Error('Failed to parse API response: ' + err.message));
          }
        });
      }
    );

    req.on('error', (err) => reject(err));
    req.write(body);
    req.end();
  });
}

// ---------------------------------------------------------------------------
// IPC
// ---------------------------------------------------------------------------
ipcMain.handle('notes:list', () => listNotes());
ipcMain.handle('notes:read', (_e, name) => readNote(name));
ipcMain.handle('config:get', () => ({ ...config }));

ipcMain.handle('config:set', (_e, patch) => {
  config = { ...config, ...patch };
  if (typeof patch.opacity === 'number' && win) {
    win.setOpacity(Math.max(0.2, Math.min(1, patch.opacity)));
  }
  if (typeof patch.stealth === 'boolean') {
    applyStealth(patch.stealth);
  }
  saveConfig(config);
  return { ...config };
});

ipcMain.handle('ai:ask', async (_e, { noteText, prompt }) => {
  return callAnthropic(noteText, prompt);
});

ipcMain.handle('window:close', () => {
  if (win) win.close();
});

// ---------------------------------------------------------------------------
// Global shortcuts (work even when the overlay is not focused)
// ---------------------------------------------------------------------------
function registerShortcuts() {
  // Toggle visibility -- the panic hide/show.
  globalShortcut.register('CommandOrControl+Shift+Space', () => {
    if (!win) return;
    if (win.isVisible()) win.hide();
    else win.show();
  });

  // Toggle click-through: when on, mouse events pass through the overlay to
  // the app behind it, so it behaves like a pure heads-up display.
  globalShortcut.register('CommandOrControl+Shift+X', () => {
    if (!win) return;
    clickThrough = !clickThrough;
    win.setIgnoreMouseEvents(clickThrough, { forward: true });
    win.webContents.send('state:clickThrough', clickThrough);
  });

  // Toggle stealth (screen-capture exclusion) on the fly.
  globalShortcut.register('CommandOrControl+Shift+H', () => {
    applyStealth(!config.stealth);
    saveConfig(config);
    if (win) win.webContents.send('state:stealth', config.stealth);
  });

  // Nudge opacity down / up.
  globalShortcut.register('CommandOrControl+Shift+Down', () => {
    config.opacity = Math.max(0.2, +(config.opacity - 0.05).toFixed(2));
    if (win) win.setOpacity(config.opacity);
    saveConfig(config);
  });
  globalShortcut.register('CommandOrControl+Shift+Up', () => {
    config.opacity = Math.min(1, +(config.opacity + 0.05).toFixed(2));
    if (win) win.setOpacity(config.opacity);
    saveConfig(config);
  });
}

// ---------------------------------------------------------------------------
// Lifecycle
// ---------------------------------------------------------------------------
app.whenReady().then(() => {
  // Hide from the macOS dock as well (Windows/Linux ignore this).
  if (process.platform === 'darwin' && app.dock) app.dock.hide();

  createWindow();
  registerShortcuts();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('will-quit', () => globalShortcut.unregisterAll());

// Keep running in the background even when the window is hidden/closed.
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
