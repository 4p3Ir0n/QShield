'use strict';

const api = window.assistant;

const el = {
  noteSelect: document.getElementById('noteSelect'),
  content: document.getElementById('content'),
  aiInput: document.getElementById('aiInput'),
  aiOutput: document.getElementById('aiOutput'),
  askBtn: document.getElementById('askBtn'),
  settingsBtn: document.getElementById('settingsBtn'),
  settings: document.getElementById('settings'),
  closeBtn: document.getElementById('closeBtn'),
  opacity: document.getElementById('opacity'),
  stealth: document.getElementById('stealth'),
  apiKey: document.getElementById('apiKey'),
  stealthDot: document.getElementById('stealthDot'),
};

let currentNoteText = '';

// ---------------------------------------------------------------------------
// Minimal, safe Markdown -> HTML renderer.
// Escapes everything first, then applies a small set of formatting rules, so
// note content can never inject markup.
// ---------------------------------------------------------------------------
function escapeHtml(s) {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

function renderMarkdown(md) {
  const lines = escapeHtml(md).split('\n');
  const out = [];
  let inList = false;
  let inCode = false;

  const closeList = () => {
    if (inList) {
      out.push('</ul>');
      inList = false;
    }
  };

  for (let raw of lines) {
    if (/^```/.test(raw)) {
      if (inCode) {
        out.push('</code></pre>');
        inCode = false;
      } else {
        closeList();
        out.push('<pre><code>');
        inCode = true;
      }
      continue;
    }
    if (inCode) {
      out.push(raw + '\n');
      continue;
    }

    const h = raw.match(/^(#{1,3})\s+(.*)$/);
    if (h) {
      closeList();
      const level = h[1].length;
      out.push(`<h${level}>${inline(h[2])}</h${level}>`);
      continue;
    }

    if (/^\s*[-*]\s+/.test(raw)) {
      if (!inList) {
        out.push('<ul>');
        inList = true;
      }
      out.push(`<li>${inline(raw.replace(/^\s*[-*]\s+/, ''))}</li>`);
      continue;
    }

    closeList();
    if (raw.trim() === '') {
      out.push('');
    } else {
      out.push(`<p>${inline(raw)}</p>`);
    }
  }
  if (inCode) out.push('</code></pre>');
  closeList();
  return out.join('\n');
}

function inline(s) {
  return s
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>')
    .replace(
      /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener">$1</a>'
    );
}

// ---------------------------------------------------------------------------
// Notes
// ---------------------------------------------------------------------------
async function loadNotesList() {
  const notes = await api.listNotes();
  el.noteSelect.innerHTML = '';
  if (!notes.length) {
    const opt = document.createElement('option');
    opt.textContent = 'No notes found in ./notes';
    el.noteSelect.appendChild(opt);
    return;
  }
  for (const n of notes) {
    const opt = document.createElement('option');
    opt.value = n;
    opt.textContent = n.replace(/\.(md|txt|markdown)$/i, '');
    el.noteSelect.appendChild(opt);
  }
  await openNote(notes[0]);
}

async function openNote(name) {
  try {
    currentNoteText = await api.readNote(name);
    el.content.innerHTML = renderMarkdown(currentNoteText);
    el.content.scrollTop = 0;
  } catch (err) {
    el.content.innerHTML = `<p class="muted">Could not open note: ${escapeHtml(
      err.message
    )}</p>`;
  }
}

el.noteSelect.addEventListener('change', (e) => openNote(e.target.value));

// ---------------------------------------------------------------------------
// AI ask
// ---------------------------------------------------------------------------
async function ask() {
  const prompt = el.aiInput.value.trim() || 'Summarize this note.';
  if (!currentNoteText) return;
  el.askBtn.disabled = true;
  el.aiOutput.classList.remove('hidden');
  el.aiOutput.textContent = 'Thinking…';
  try {
    const answer = await api.ask(currentNoteText, prompt);
    el.aiOutput.textContent = answer;
  } catch (err) {
    el.aiOutput.textContent = '⚠ ' + err.message;
  } finally {
    el.askBtn.disabled = false;
  }
}

el.askBtn.addEventListener('click', ask);
el.aiInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') ask();
});

// ---------------------------------------------------------------------------
// Settings
// ---------------------------------------------------------------------------
el.settingsBtn.addEventListener('click', () =>
  el.settings.classList.toggle('hidden')
);

el.closeBtn.addEventListener('click', () => api.close());

el.opacity.addEventListener('input', (e) =>
  api.setConfig({ opacity: parseFloat(e.target.value) })
);

el.stealth.addEventListener('change', (e) => {
  api.setConfig({ stealth: e.target.checked });
  updateStealthDot(e.target.checked);
});

let apiKeyTimer = null;
el.apiKey.addEventListener('input', (e) => {
  clearTimeout(apiKeyTimer);
  apiKeyTimer = setTimeout(
    () => api.setConfig({ anthropicApiKey: e.target.value.trim() }),
    400
  );
});

function updateStealthDot(on) {
  el.stealthDot.classList.toggle('off', !on);
  el.stealthDot.title = on
    ? 'Stealth ON — hidden from screen-share'
    : 'Stealth OFF — visible on screen-share';
}

// React to global-shortcut-driven state changes from the main process.
api.onStealth((on) => {
  el.stealth.checked = on;
  updateStealthDot(on);
});
api.onClickThrough((on) => {
  document.title = on ? 'Notes (click-through)' : 'Notes';
});

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------
(async function init() {
  const cfg = await api.getConfig();
  el.opacity.value = cfg.opacity;
  el.stealth.checked = cfg.stealth;
  el.apiKey.value = cfg.anthropicApiKey || '';
  updateStealthDot(cfg.stealth);
  await loadNotesList();
})();
