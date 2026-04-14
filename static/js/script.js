const chatWindow  = document.getElementById('chatWindow');
const userInput   = document.getElementById('userInput');
const sendBtn     = document.getElementById('sendBtn');
const suggestions = document.getElementById('suggestions');

// Send on Enter key
userInput.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) sendMessage();
});

// Use a suggestion chip
function useChip(btn) {
  userInput.value = btn.textContent;
  userInput.focus();
  sendMessage();
}

// ── Send message ──
async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;

  // Hide suggestions after first use
  suggestions.style.display = 'none';

  // Show user bubble
  appendUserBubble(text);
  userInput.value = '';
  setLoading(true);

  // Show typing indicator
  const typingEl = appendTyping();

  try {
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text })
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const data = await response.json();
    typingEl.remove();
    appendBotBubble(data);

  } catch (err) {
    typingEl.remove();
    appendErrorBubble(err.message);
  } finally {
    setLoading(false);
  }
}

// ── Append user message ──
function appendUserBubble(text) {
  const row = document.createElement('div');
  row.className = 'msg-row user';
  row.innerHTML = `
    <div class="bubble">${escapeHtml(text)}</div>
    <div class="timestamp">${getTime()}</div>
  `;
  chatWindow.appendChild(row);
  scrollBottom();
}

// ── Append typing indicator ──
function appendTyping() {
  const row = document.createElement('div');
  row.className = 'msg-row bot';
  row.innerHTML = `
    <div class="typing-indicator">
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
    </div>
  `;
  chatWindow.appendChild(row);
  scrollBottom();
  return row;
}

// ── Append bot response ──
function appendBotBubble(data) {
  const row = document.createElement('div');
  row.className = 'msg-row bot';

  // "Issue not found" response
  if (data.response) {
    row.innerHTML = `
      <div class="bubble">
        <div class="not-found">${escapeHtml(data.response)}</div>
        ${data.confidence !== undefined
          ? `<div style="margin-top:8px; font-size:11px; color:var(--muted); font-family:var(--mono)">
              Confidence: ${(data.confidence * 100).toFixed(1)}%
             </div>`
          : ''}
      </div>
      <div class="timestamp">${getTime()}</div>
    `;
  }

  // Matched problem response
  else if (data.problem) {
    const causesHtml = (data.causes || [])
      .map(c => `<li>${escapeHtml(c)}</li>`)
      .join('');
    const solutionsHtml = (data.solutions || [])
      .map(s => `<li>${escapeHtml(s)}</li>`)
      .join('');

    const pct = Math.round((data.confidence || 0) * 100);

    row.innerHTML = `
      <div class="bubble" style="max-width:85%">
        <div class="result-card">

          <div class="result-problem">⚙ ${escapeHtml(data.problem)}</div>

          <div class="result-section">
            <label>Possible Causes</label>
            <ul class="result-list causes">${causesHtml}</ul>
          </div>

          <div class="result-section">
            <label>Recommended Solutions</label>
            <ul class="result-list solutions">${solutionsHtml}</ul>
          </div>

          <div class="confidence-bar">
            <span>Match</span>
            <div class="bar-track">
              <div class="bar-fill" style="width:${pct}%"></div>
            </div>
            <span class="confidence-value">${pct}%</span>
          </div>

        </div>
      </div>
      <div class="timestamp">${getTime()}</div>
    `;
  }

  // Unexpected format fallback
  else {
    row.innerHTML = `
      <div class="bubble">${escapeHtml(JSON.stringify(data))}</div>
      <div class="timestamp">${getTime()}</div>
    `;
  }

  chatWindow.appendChild(row);
  scrollBottom();
}

// ── Append network/server error ──
function appendErrorBubble(message) {
  const row = document.createElement('div');
  row.className = 'msg-row bot';
  row.innerHTML = `
    <div class="bubble">
      <div class="not-found">Connection error — ${escapeHtml(message)}</div>
    </div>
    <div class="timestamp">${getTime()}</div>
  `;
  chatWindow.appendChild(row);
  scrollBottom();
}

// ── Helpers ──
function scrollBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function setLoading(on) {
  sendBtn.disabled  = on;
  userInput.disabled = on;
}

function getTime() {
  return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}