'use strict';

const { contextBridge, ipcRenderer } = require('electron');

// Expose a minimal, explicit API to the renderer. No direct Node access.
contextBridge.exposeInMainWorld('assistant', {
  listNotes: () => ipcRenderer.invoke('notes:list'),
  readNote: (name) => ipcRenderer.invoke('notes:read', name),
  getConfig: () => ipcRenderer.invoke('config:get'),
  setConfig: (patch) => ipcRenderer.invoke('config:set', patch),
  ask: (noteText, prompt) => ipcRenderer.invoke('ai:ask', { noteText, prompt }),
  close: () => ipcRenderer.invoke('window:close'),

  onClickThrough: (cb) =>
    ipcRenderer.on('state:clickThrough', (_e, v) => cb(v)),
  onStealth: (cb) => ipcRenderer.on('state:stealth', (_e, v) => cb(v)),
});
