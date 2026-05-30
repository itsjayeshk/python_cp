
  // ── CONFIG ────────────────────────────────────────────────
  const BACKEND = "http://localhost:5000";
  // ─────────────────────────────────────────────────────────

  let history = [];
  let qCount = 0;
  let gameOver = false;
  let loading = false;

  const chat = document.getElementById('chat');
  const input = document.getElementById('userinput');
  const sendBtn = document.getElementById('sendbtn');
  const qcountEl = document.getElementById('qcount');
  const pbar = document.getElementById('pbar');
  const quickBtns = document.getElementById('quick-btns');
  const errMsg = document.getElementById('errmsg');

  function setLoading(v) {
    loading = v;
    sendBtn.disabled = v;
    input.disabled = v;
    quickBtns.querySelectorAll('button').forEach(b => b.disabled = v);
  }

  function addMsg(role, text) {
    const wrap = document.createElement('div');
    wrap.className = 'msg ' + role;
    if (role === 'ai') {
      const icon = document.createElement('div');
      icon.className = 'msg-icon';
      icon.textContent = '🦉';
      wrap.appendChild(icon);
    }
    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble';
    bubble.textContent = text;
    wrap.appendChild(bubble);
    chat.appendChild(wrap);
    chat.scrollTop = chat.scrollHeight;
  }

  function addTyping() {
    const wrap = document.createElement('div');
    wrap.className = 'msg ai';
    wrap.id = 'typing';
    const icon = document.createElement('div');
    icon.className = 'msg-icon';
    icon.textContent = '🦉';
    wrap.appendChild(icon);
    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble';
    bubble.innerHTML = '<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>';
    wrap.appendChild(bubble);
    chat.appendChild(wrap);
    chat.scrollTop = chat.scrollHeight;
  }

  function removeTyping() {
    const t = document.getElementById('typing');
    if (t) t.remove();
  }

  function updateProgress() {
    const pct = Math.min((qCount / 20) * 100, 100);
    pbar.style.width = pct + '%';
    qcountEl.textContent = 'Q ' + qCount;
  }

  function isGuess(text) {
    return /is your animal/i.test(text);
  }
  
  function setGuessButtons() {
    if(qCount != 1 || history.length != 2){
      quickBtns.innerHTML = `
      <button class="btn-quick yes" onclick="sendQuick('Yes, that is correct!')">✓ Yes!</button>
      <button class="btn-quick no" onclick="sendQuick('No, that is wrong.')">✗ No</button>
    `;

    }
    
  }
  

  function setNormalButtons() {
    quickBtns.innerHTML = `
      <button class="btn-quick yes" onclick="sendQuick('Yes')">Yes</button>
      <button class="btn-quick no" onclick="sendQuick('No')">No</button>
      <button class="btn-quick maybe" onclick="sendQuick('Sometimes')">Sometimes</button>
      <button class="btn-quick" onclick="sendQuick('I don\\'t know')">Not sure</button>
    `;
  }

  function showWin() {
    gameOver = true;
    quickBtns.style.display = 'none';
    document.querySelector('.input-row').style.display = 'none';

    const winBox = document.createElement('div');
    winBox.className = 'win-box';
    winBox.innerHTML = `
      <span class="emoji">🎉</span>
      <div class="win-title">Got it!</div>
      <div class="win-sub">Solved in ${qCount} question${qCount !== 1 ? 's' : ''}</div>
      <button class="btn-restart" onclick="restart()">Play again</button>
    `;
    chat.after(winBox);
  }

  async function callBackend(endpoint, body) {
    errMsg.style.display = 'none';
    setLoading(true);
    addTyping();

    try {
      const res = await fetch(BACKEND + endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });

      const data = await res.json();
      removeTyping();

      if (data.error) throw new Error(data.error);

      return data;
    } catch (e) {
      removeTyping();
      errMsg.style.display = 'block';
      console.error(e);
      return null;
    } finally {
      setLoading(false);
    }
  }

  async function startGame() {
    const data = await callBackend('/start', {});
    if (!data) return;

    history = data.messages;
    qCount = 1;
    updateProgress();
    addMsg('ai', data.reply);

    if (isGuess(data.reply)) setGuessButtons();
    else setNormalButtons();
  }

  async function sendQuick(val) {
    if (loading || gameOver) return;
    addMsg('user', val);

    // If they confirm a correct guess → show win
    if (/yes.*correct/i.test(val)) {
      const data = await callBackend('/chat', { message: val, history });
      if (!data) return;
      history = data.history;
      qCount++;
      updateProgress();
      addMsg('ai', data.reply);
      setTimeout(showWin, 600);
      return;
    }

    const data = await callBackend('/chat', { message: val, history });
    if (!data) return;

    history = data.history;
    qCount++;
    updateProgress();
    addMsg('ai', data.reply);

    if (isGuess(data.reply)) setGuessButtons();
    else setNormalButtons();
  }

  async function sendMsg() {
    if (loading || gameOver) return;
    const val = input.value.trim();
    if (!val) return;
    input.value = '';
    addMsg('user', val);

    const data = await callBackend('/chat', { message: val, history });
    if (!data) return;

    history = data.history;
    qCount++;
    updateProgress();
    addMsg('ai', data.reply);

    if (isGuess(data.reply)) setGuessButtons();
    else setNormalButtons();
  }

  function restart() {
    history = [];
    qCount = 0;
    gameOver = false;
    chat.innerHTML = '';
    updateProgress();
    quickBtns.style.display = 'flex';
    document.querySelector('.input-row').style.display = 'flex';
    document.querySelector('.win-box')?.remove();
    startGame();
  }

  startGame();
