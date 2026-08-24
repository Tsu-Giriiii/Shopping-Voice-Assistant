const micBtn = document.getElementById('micBtn');
const statusEl = document.getElementById('status');
const transcriptEl = document.getElementById('transcript');
const loadingEl = document.getElementById('loading');
const listEl = document.getElementById('shoppingList');
const suggestionsEl = document.getElementById('suggestionsList');
const langSelect = document.getElementById('langSelect');
const clearBtn = document.getElementById('clearBtn');
const searchResultsEl = document.getElementById('searchResults');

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
  searchResultsEl.innerHTML = '';

  if (data.action === 'added') {
    const unit = data.item.unit ? ` ${data.item.unit}` : '';
    statusEl.textContent = `Added "${data.item.name}" (x${data.item.quantity}${unit}) to ${data.item.category}.`;
    if (data.substitute_suggestion) {
      const opts = data.substitute_suggestion.options.join(', ');
      statusEl.textContent += ` Tip: substitutes available — ${opts}.`;
    }
  } else if (data.action === 'updated') {
    const unit = data.item.unit ? ` ${data.item.unit}` : '';
    statusEl.textContent = `Updated "${data.item.name}" to x${data.item.quantity}${unit}.`;
  } else if (data.action === 'rejected') {
    statusEl.textContent = data.message;
  } else if (data.action === 'error') {
    statusEl.textContent = data.message;
  } else if (data.action === 'removed') {
    statusEl.textContent = `Removed "${data.item_name}" from your list.`;
  } else if (data.action === 'not_found') {
    statusEl.textContent = `Couldn't find "${data.item_name}" on your list.`;
  } else if (data.action === 'search_results') {
    if (data.results.length) {
      statusEl.textContent = `Found ${data.results.length} matching product(s):`;
      renderSearchResults(data.results);
    } else {
      statusEl.textContent = `No matches found for "${data.parsed.item_text || data.parsed.raw_text}".`;
    }
  } else if (data.error) {
    statusEl.textContent = data.error;
  }
}

function renderSearchResults(results) {
  searchResultsEl.innerHTML = results.map(r => `
    <div class="search-result-card" data-item="${r.name}">
      <div class="sr-name">${r.name} <span class="sr-price">₹${r.price}/${r.unit}</span></div>
      <div class="sr-brands">${r.brands.length ? r.brands.join(', ') : 'Generic'}</div>
      <button class="sr-add-btn" data-item="${r.name}">+ Add to list</button>
    </div>
  `).join('');

  document.querySelectorAll('.sr-add-btn').forEach(btn => {
    btn.addEventListener('click', () => sendCommand(`add ${btn.dataset.item}`));
  });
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
          <span class="item-qty">x${it.quantity}${it.unit ? ' ' + it.unit : ''}</span>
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
