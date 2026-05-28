// ── APP ──

let currentCharId = null;
let chatHistory = [];

// ── INIT ──
(async () => {
  await loadCharacters();
  buildRoster();

  const firstChar = Object.keys(CHARACTERS)[0];
  await activateCharacter(firstChar, true);

  // Preload other sprites quietly
  Object.entries(CHARACTERS).forEach(([id, char]) => {
    if (id !== firstChar) preloadSprite(char.sprite);
  });
})();

document.getElementById('user-input').addEventListener('keydown', e => {
  if (e.key === 'Enter') sendMessage();
});

// ── LOAD CHARACTERS FROM API ──
async function loadCharacters() {
  try {
    const res = await fetch(`${API_BASE}/characters`);
    const data = await res.json();

    // Merge API metadata with local sprite paths
    CHARACTERS = {};
    for (const [id, char] of Object.entries(data)) {
      CHARACTERS[id] = {
        ...char,
        sprite: `sprites/${id}.png`,
      };
    }
  } catch (err) {
    console.error('Could not load characters from API:', err);
    // Fallback so the UI doesn't die completely
    CHARACTERS = {
      brother: {
        name: 'Brother', emoji: '⚽', color: 'brother',
        triggerNames: ['brother', 'bro'],
        greeting: "Hey! I'm Brother! ⚽",
        farewell: "BYE BYE! ⚽💙",
        sprite: 'sprites/brother.png',
      }
    };
  }
}

// ── ROSTER BUTTONS ──
function buildRoster() {
  const roster = document.getElementById('char-roster');
  roster.innerHTML = '';
  Object.entries(CHARACTERS).forEach(([id, char]) => {
    const btn = document.createElement('button');
    btn.className = 'char-btn';
    btn.id = `btn-${id}`;
    btn.textContent = `${char.emoji} ${char.name.split(' ')[0]}`;
    btn.onclick = () => switchCharacter(id);
    roster.appendChild(btn);
  });
}

function updateRoster(activeId) {
  Object.keys(CHARACTERS).forEach(id => {
    const btn = document.getElementById(`btn-${id}`);
    if (!btn) return;
    btn.className = `char-btn${id === activeId ? ` active-${CHARACTERS[id].color}` : ''}`;
  });
}

// ── ACTIVATE CHARACTER (no transition, used on init) ──
async function activateCharacter(charId, isInit = false) {
  currentCharId = charId;
  chatHistory = [];

  const char = CHARACTERS[charId];

  document.getElementById('char-name').textContent = char.name;
  document.getElementById('char-name').className = `char-name-badge ${char.color}`;
  document.getElementById('char-glow').className = `char-glow ${char.color}`;
  document.getElementById('send-btn').className = char.color;
  updateRoster(charId);

  await playAnim('idle', char.sprite);

  if (isInit) {
    addMessage('ai', char.greeting, charId);
  }
}

// ── SWITCH CHARACTER (with transition) ──
async function switchCharacter(charId) {
  if (charId === currentCharId) return;

  const oldChar = CHARACTERS[currentCharId];
  setInputEnabled(false);

  // Get handoff summary from API
  let summary = '';
  try {
    const res = await fetch(`${API_BASE}/switch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from_character: currentCharId, history: chatHistory })
    });
    const data = await res.json();
    summary = data.summary || '';
  } catch (_) {}

  // Exit animation
  await new Promise(resolve => playAnim('exit', oldChar.sprite, resolve));

  // Flash
  const flash = document.getElementById('switch-flash');
  flash.classList.add('flash');
  setTimeout(() => flash.classList.remove('flash'), 250);

  const newChar = CHARACTERS[charId];
  if (summary) addSysMsg(`💬 ${summary}`);
  addSysMsg(`${newChar.emoji} ${newChar.name} joined the chat`);

  await activateCharacter(charId);
  addMessage('ai', newChar.greeting, charId);
  setInputEnabled(true);
}

// ── SEND MESSAGE ──
async function sendMessage() {
  const input = document.getElementById('user-input');
  const text = input.value.trim();
  if (!text) return;

  input.value = '';
  addMessage('user', text);
  chatHistory.push({ role: 'user', content: text });

  // Check for natural language character switch
  const switchTarget = detectSwitch(text);
  if (switchTarget && switchTarget !== currentCharId) {
    switchCharacter(switchTarget);
    return;
  }

  setInputEnabled(false);
  showTyping(true);

  const char = CHARACTERS[currentCharId];
  playAnim('talk', char.sprite);

  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        character: currentCharId,
        message: text,
        history: chatHistory
      })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || 'API error');
    }

    const data = await response.json();
    const reply = data.reply;

    showTyping(false);
    await playAnim('talk', char.sprite);
    playAnim('idle', char.sprite);

    addMessage('ai', reply, currentCharId);
    chatHistory.push({ role: 'assistant', content: reply });

  } catch (err) {
    showTyping(false);
    playAnim('idle', char.sprite);
    const isConn = err.message.includes('fetch') || err.message.includes('Failed');
    addMessage('ai',
      isConn
        ? "I'm gonna need Dad for that one... is the server running? DAD! DAAAAD!"
        : `Uh oh, something broke: ${err.message}`,
      currentCharId
    );
  }

  setInputEnabled(true);
}

// ── SWITCH DETECTION ──
function detectSwitch(text) {
  for (const [id, char] of Object.entries(CHARACTERS)) {
    for (const trigger of char.triggerNames) {
      const regex = new RegExp(`\\b${trigger}\\b`, 'i');
      if (regex.test(text)) return id;
    }
  }
  return null;
}

// ── UI HELPERS ──
function addMessage(role, text, charId) {
  const msgs = document.getElementById('messages');
  const div = document.createElement('div');
  const char = CHARACTERS[charId || currentCharId];

  if (role === 'user') {
    div.className = 'msg user';
    div.innerHTML = `<div class="msg-sender">You</div><div class="msg-bubble">${esc(text)}</div>`;
  } else {
    div.className = `msg ai ${char.color}`;
    div.innerHTML = `<div class="msg-sender">${char.name}</div><div class="msg-bubble">${esc(text)}</div>`;
  }

  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function addSysMsg(text) {
  const msgs = document.getElementById('messages');
  const div = document.createElement('div');
  div.className = 'sys-msg';
  div.textContent = text;
  msgs.appendChild(div);
  msgs.scrollTop = msgs.scrollHeight;
}

function showTyping(show) {
  document.getElementById('typing').classList.toggle('show', show);
  document.getElementById('messages').scrollTop = document.getElementById('messages').scrollHeight;
}

function setInputEnabled(enabled) {
  const input = document.getElementById('user-input');
  input.disabled = !enabled;
  document.getElementById('send-btn').disabled = !enabled;
  if (enabled) input.focus();
}

function esc(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>');
}
