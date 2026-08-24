const micBtn = document.getElementById('micBtn');
const statusEl = document.getElementById('status');
const transcriptEl = document.getElementById('transcript');
const loadingEl = document.getElementById('loading');
const listEl = document.getElementById('shoppingList');
const suggestionsEl = document.getElementById('suggestionsList');
const langSelect = document.getElementById('langSelect');
const clearBtn = document.getElementById('clearBtn');
const printListBtn = document.getElementById('printListBtn');
const searchResultsEl = document.getElementById('searchResults');
const readListBtn = document.getElementById('readListBtn');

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

// Direct "Clear all" button -- same end result as saying "clear my list",
// just skipped straight to the API instead of round-tripping through NLP.
clearBtn.addEventListener('click', async () => {
  await fetch('/api/list/clear', { method: 'POST' });
  statusEl.textContent = 'Your shopping list has been cleared.';
  loadList();
  loadSuggestions();
});

// "Read my list" button -- does the exact same thing the "show my list" /
// "read my list" voice command does (both go through /api/command with the
// "list" intent), then speaks the result aloud if the browser supports it.
readListBtn.addEventListener('click', () => {
  sendCommand('read my list');
});

// "Download PDF" button -- does the exact same thing the "print my list" /
// "download my list" voice command does.
printListBtn.addEventListener('click', () => {
  sendCommand('print my list');
});

function speak(text) {
  if (!('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = LANG_CODES[langSelect.value] || 'en-US';
  window.speechSynthesis.speak(utter);
}

function downloadListPdf() {
  window.location.href = '/api/list/pdf';
}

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
    const brand = data.item.brand ? ` ${data.item.brand}` : '';
    const price = data.item.subtotal != null ? ` — ₹${data.item.subtotal}` : '';
    statusEl.textContent = `Added "${data.item.name}"${brand} (x${data.item.quantity}${unit}) to ${data.item.category}.${price}`;
    if (data.substitute_suggestion) {
      const opts = data.substitute_suggestion.options.join(', ');
      statusEl.textContent += ` Tip: substitutes available — ${opts}.`;
    }
  } else if (data.action === 'list_result') {
    // Only "show/read/what's on my list" (this action) speaks aloud --
    // "print my list" resolves to the separate print_ready action below
    // and never triggers text-to-speech.
    statusEl.textContent = data.message;
    speak(data.message);
  } else if (data.action === 'updated') {
    const unit = data.item.unit ? ` ${data.item.unit}` : '';
    statusEl.textContent = `Updated "${data.item.name}" to x${data.item.quantity}${unit}.`;
  } else if (data.action === 'cleared') {
    statusEl.textContent = data.message;
  } else if (data.action === 'print_ready') {
    statusEl.textContent = data.message;
    if (data.parsed && data.parsed.intent === 'print') {
      downloadListPdf();
    }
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
  searchResultsEl.innerHTML = results.map(r => {
    const brandEntries = Object.entries(r.brands || {});
    const brandRows = brandEntries.length
      ? brandEntries.map(([brand, price]) => `
          <div class="sr-brand-row">
            <span>${brand}</span>
            <span class="sr-price">₹${price}/${r.unit}</span>
            <button class="sr-add-btn" data-item="${r.name}" data-brand="${brand}">+ Add</button>
          </div>
        `).join('')
      : `
          <div class="sr-brand-row">
            <span>Generic</span>
            <span class="sr-price">₹${r.base_price}/${r.unit}</span>
            <button class="sr-add-btn" data-item="${r.name}">+ Add</button>
          </div>
        `;
    return `
      <div class="search-result-card" data-item="${r.name}">
        <div class="sr-name">${r.name} <span class="sr-category">${r.category}</span></div>
        ${brandRows}
      </div>
    `;
  }).join('');

  document.querySelectorAll('.sr-add-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const brand = btn.dataset.brand;
      sendCommand(brand ? `add ${brand} ${btn.dataset.item}` : `add ${btn.dataset.item}`);
    });
  });
}

async function loadList() {
  const res = await fetch('/api/list');
  const data = await res.json();
  renderList(data.list);
}

function formatQty(q) {
  return Number.isInteger(q) ? String(q) : String(q);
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
          <span class="item-name">${it.name}${it.brand ? ` <span class="item-brand">(${it.brand})</span>` : ''}</span>
          <span class="item-qty">
            x${formatQty(it.quantity)}${it.unit ? ' ' + it.unit : ''}
            ${it.subtotal != null ? `<span class="item-price">₹${it.subtotal}</span>` : ''}
          </span>
        </div>
      `).join('')}
    </div>
  `).join('');

  const total = items.reduce((sum, it) => sum + (it.subtotal || 0), 0);
  if (total > 0) {
    listEl.innerHTML += `<div class="list-total">Estimated total: ₹${total.toFixed(2)}</div>`;
  }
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
