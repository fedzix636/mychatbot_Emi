// ============================================================
//  MYCHATBOT — CHAT.JS
//  Cały JavaScript odpowiedzialny za działanie czatu
// ============================================================

// --- STAN APLIKACJI ---
let botName = 'Emi';
let isWaiting = false;  // czy bot "myśli"

// --- INICJALIZACJA ---
document.addEventListener('DOMContentLoaded', () => {
  loadHistory();         // Wczytaj historię z serwera
  loadTheme();           // Zastosuj zapisany motyw
  document.getElementById('user-input').focus();
});

// ============================================================
//  WYSYŁANIE WIADOMOŚCI
// ============================================================
async function sendMessage() {
  const input = document.getElementById('user-input');
  const message = input.value.trim();

  // Nie wysyłaj pustych wiadomości ani gdy bot jeszcze odpowiada
  if (!message || isWaiting) return;

  // Wyczyść pole i dodaj wiadomość użytkownika
  input.value = '';
  addMessage('user', message);

  // Zablokuj przycisk i pokaż animację
  setWaiting(true);
  showThinking();

  try {
    // Wyślij zapytanie do serwera
    const response = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, bot_name: botName })
    });

    if (!response.ok) throw new Error('Błąd serwera');

    const data = await response.json();

    // Usuń animację myślenia i dodaj odpowiedź
    removeThinking();
    addMessage('bot', data.response);

  } catch (error) {
    removeThinking();
    addMessage('bot', '⚠️ Ups! Coś poszło nie tak. Sprawdź czy serwer działa.');
    console.error('Błąd:', error);
  } finally {
    setWaiting(false);
    input.focus();
  }
}

// Obsługa klawisza Enter
function handleKeyDown(event) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    sendMessage();
  }
}

// ============================================================
//  TWORZENIE WIADOMOŚCI W DOM
// ============================================================
function addMessage(role, text) {
  const container = document.getElementById('messages');

  const messageDiv = document.createElement('div');
  messageDiv.className = `message ${role === 'user' ? 'user-message' : 'bot-message'}`;

  const avatar = document.createElement('div');
  avatar.className = 'avatar';

  if (role === 'bot') {
    avatar.className += ' bot-avatar';
    avatar.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
      <rect x="3" y="6" width="18" height="13" rx="3"/>
      <circle cx="8.5" cy="12" r="1.5"/>
      <circle cx="15.5" cy="12" r="1.5"/>
      <path d="M9 3h6M12 3v3"/>
    </svg>`;
  } else {
    avatar.className += ' user-avatar-icon';
    avatar.textContent = '👤';
  }

  const bubble = document.createElement('div');
  bubble.className = 'bubble';

  // Zamień **tekst** na <strong> dla pogrubień
  const formatted = formatText(text);
  bubble.innerHTML = formatted;

  messageDiv.appendChild(avatar);
  messageDiv.appendChild(bubble);
  container.appendChild(messageDiv);

  // Przewiń na dół
  scrollToBottom();
}

// Formatowanie tekstu (markdown-lite)
function formatText(text) {
  // Pogrubienie: **tekst** → <strong>tekst</strong>
  text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  // Nowe linie → <br>
  text = text.replace(/\n/g, '<br>');
  // Zwykłe akapity
  return `<p>${text}</p>`;
}

// ============================================================
//  ANIMACJA "MYŚLENIA"
// ============================================================
function showThinking() {
  const container = document.getElementById('messages');
  const thinkingDiv = document.createElement('div');
  thinkingDiv.className = 'message bot-message';
  thinkingDiv.id = 'thinking';

  const avatar = document.createElement('div');
  avatar.className = 'avatar bot-avatar';
  avatar.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
    <rect x="3" y="6" width="18" height="13" rx="3"/>
    <circle cx="8.5" cy="12" r="1.5"/>
    <circle cx="15.5" cy="12" r="1.5"/>
    <path d="M9 3h6M12 3v3"/>
  </svg>`;

  const bubble = document.createElement('div');
  bubble.className = 'bubble thinking-bubble';
  bubble.innerHTML = '<div class="thinking-dot"></div><div class="thinking-dot"></div><div class="thinking-dot"></div>';

  thinkingDiv.appendChild(avatar);
  thinkingDiv.appendChild(bubble);
  container.appendChild(thinkingDiv);
  scrollToBottom();
}

function removeThinking() {
  const el = document.getElementById('thinking');
  if (el) el.remove();
}

// ============================================================
//  POMOCNICZE FUNKCJE
// ============================================================
function setWaiting(state) {
  isWaiting = state;
  document.getElementById('send-btn').disabled = state;
}

function scrollToBottom() {
  const container = document.getElementById('messages');
  container.scrollTop = container.scrollHeight;
}

// ============================================================
//  HISTORIA ROZMOWY
// ============================================================
async function loadHistory() {
  try {
    const response = await fetch('/history');
    const data = await response.json();

    botName = data.bot_name || 'Emi';
    updateBotNameUI();

    // Wczytaj poprzednie wiadomości
    if (data.conversation && data.conversation.length > 0) {
      // Ukryj wiadomość powitalną jeśli jest historia
      const welcomeMsg = document.querySelector('.bot-message');
      if (welcomeMsg) welcomeMsg.style.display = 'none';

      data.conversation.forEach(msg => {
        addMessage(msg.role, msg.content);
      });
    }
  } catch (e) {
    console.log('Nie udało się wczytać historii:', e);
  }
}

async function clearHistory() {
  try {
    await fetch('/clear', { method: 'POST' });

    // Wyczyść kontener i pokaż powitalną wiadomość
    const container = document.getElementById('messages');
    container.innerHTML = `
      <div class="message bot-message">
        <div class="avatar bot-avatar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <rect x="3" y="6" width="18" height="13" rx="3"/>
            <circle cx="8.5" cy="12" r="1.5"/>
            <circle cx="15.5" cy="12" r="1.5"/>
            <path d="M9 3h6M12 3v3"/>
          </svg>
        </div>
        <div class="bubble">
          <p>Czat wyczyszczony! Możemy zacząć od nowa 🔄</p>
          <p>Zapytaj mnie o cokolwiek!</p>
        </div>
      </div>
    `;
  } catch (e) {
    console.error('Błąd czyszczenia historii:', e);
  }
}

// ============================================================
//  USTAWIENIA — ZMIANA NAZWY BOTA
// ============================================================
async function saveBotName() {
  const input = document.getElementById('bot-name-input');
  const newName = input.value.trim();
  if (!newName) return;

  try {
    const response = await fetch('/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ bot_name: newName })
    });
    const data = await response.json();

    botName = data.bot_name;
    updateBotNameUI();

    // Pokaż komunikat sukcesu
    const msg = document.getElementById('name-saved-msg');
    msg.style.display = 'block';
    setTimeout(() => { msg.style.display = 'none'; }, 3000);
    input.value = '';

  } catch (e) {
    console.error('Błąd zapisywania nazwy:', e);
  }
}

function updateBotNameUI() {
  const headerName = document.getElementById('header-bot-name');
  const welcomeName = document.getElementById('welcome-bot-name');
  if (headerName) headerName.textContent = botName;
  if (welcomeName) welcomeName.textContent = botName;
}

// ============================================================
//  MOTYWY (CIEMNY / JASNY)
// ============================================================
function setTheme(theme) {
  if (theme === 'light') {
    document.body.classList.add('light-theme');
  } else {
    document.body.classList.remove('light-theme');
  }
  localStorage.setItem('chatbot-theme', theme);

  document.getElementById('btn-dark').classList.toggle('active', theme === 'dark');
  document.getElementById('btn-light').classList.toggle('active', theme === 'light');
}

function loadTheme() {
  const saved = localStorage.getItem('chatbot-theme') || 'dark';
  setTheme(saved);
}

// ============================================================
//  NAWIGACJA (PANELE)
// ============================================================
function showPanel(name) {
  // Ukryj wszystkie panele
  document.querySelectorAll('.panel').forEach(p => p.classList.add('hidden'));
  // Pokaż wybrany
  document.getElementById(`panel-${name}`).classList.remove('hidden');

  // Zaktualizuj nawigację
  document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
  event.currentTarget.classList.add('active');

  // Zamknij sidebar na mobile
  if (window.innerWidth <= 640) closeSidebar();
}

// ============================================================
//  SIDEBAR (MOBILE)
// ============================================================
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  sidebar.classList.toggle('open');
  overlay.classList.toggle('show');
}

function closeSidebar() {
  document.getElementById('sidebar').classList.remove('open');
  document.getElementById('overlay').classList.remove('show');
}
