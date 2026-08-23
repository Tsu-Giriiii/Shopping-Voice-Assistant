const micBtn = document.getElementById('micBtn');
const statusEl = document.getElementById('status');
const transcriptEl = document.getElementById('transcript');
const loadingEl = document.getElementById('loading');
const listEl = document.getElementById('shoppingList');
const suggestionsEl = document.getElementById('suggestionsList');
const langSelect = document.getElementById('langSelect');
const clearBtn = document.getElementById('clearBtn');

const LANG_CODES = { en: 'en-US', es: 'es-ES', hi: 'hi-IN' };

let recognition = null;
const SpeechRecognitionImpl = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognitionImpl) {
  recognition = new SpeechRecognitionImpl();
  recognition.continuous = false;
  recognition.interimResults = false;

  recognition.onstart = () => {
    micBtn.classList.add('listening');
    statusEl.textContent = 'Listening…';
  };

  recognition.onend = () => {
    micBtn.classList.remove('listening');
  };

  recognition.onerror = (e) => {
    micBtn.classList.remove('listening');
    statusEl.textContent = 'Could not hear you clearly. Try again.';
    console.error('Speech recognition error', e);
  };

  recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    transcriptEl.textContent = `"${text}"`;
    sendCommand(text);
  };
} else {
  statusEl.textContent = 'Voice recognition is not supported in this browser. Try Chrome.';
  micBtn.disabled = true;
}

micBtn.addEventListener('click', () => {
  if (!recognition) return;
  recognition.lang = LANG_CODES[langSelect.value] || 'en-US';
  recognition.start();
});

clearBtn.addEventListener('click', async () => {
  await fetch('/api/list/clear', { method: 'POST' });
  loadList();
});

async function sendCommand(text) {
  loadingEl.classList.remove('hidden');
  statusEl.textContent = '';
  try {
    const res = await fetch('/api/command', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, lang: langSelect.value }),
    });
    const data = await res.json();
    handleCommandResult(data);
  } catch (err) {
    statusEl.textContent = 'Something went wrong processing that command.';
    console.error(err);
  } finally {
    loadingEl.classList.add('hidden');
    loadList();
    loadSuggestions();
  }
}

function handleCommandResult(data) {
  if (data.action === 'added') {
    statusEl.textContent = `Added "${data.item.name}" (x${data.item.quantity}) to ${data.item.category}.`;
    if (data.substitute_suggestion) {
      const opts = data.substitute_suggestion.options.join(', ');
      statusEl.textContent += ` Tip: substitutes available — ${opts}.`;
    }
  } else if (data.action === 'removed') {
    statusEl.textContent = `Removed "${data.item_name}" from your list.`;
  } else if (data.action === 'not_found') {
    statusEl.textContent = `Couldn't find "${data.item_name}" on your list.`;
  } else if (data.action === 'search_results') {
    statusEl.textContent = data.results.length
      ? `Found ${data.results.length} matching item(s).`
      : `No matches found for "${data.parsed.item}".`;
  } else if (data.error) {
    statusEl.textContent = data.error;
  }
}

async function loadList() {
  const res = await fetch('/api/list');
  const data = await res.json();
  renderList(data.list);
}

function renderList(items) {
  if (!items.length) {
    listEl.innerHTML = '<div class="empty-state">Your list is empty. Try saying "Add milk".</div>';
    return;
  }

  const groups = {};
  for (const item of items) {
    groups[item.category] = groups[item.category] || [];
    groups[item.category].push(item);
  }

  listEl.innerHTML = Object.entries(groups).map(([category, catItems]) => `
    <div class="category-group">
      <div class="category-title">${category}</div>
      ${catItems.map(it => `
        <div class="item-row">
          <span class="item-name">${it.name}</span>
          <span class="item-qty">x${it.quantity}</span>
        </div>
      `).join('')}
    </div>
  `).join('');
}

async function loadSuggestions() {
  const res = await fetch('/api/suggestions');
  const data = await res.json();
  const all = [...data.running_low, ...data.seasonal];
  if (!all.length) {
    suggestionsEl.innerHTML = '<span class="status">No suggestions yet — add a few items first.</span>';
    return;
  }
  suggestionsEl.innerHTML = all.map(s => `<div class="chip" data-item="${s.item}">${s.message}</div>`).join('');

  document.querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => sendCommand(`add ${chip.dataset.item}`));
  });
}

// initial load
loadList();
loadSuggestions();
