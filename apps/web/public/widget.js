/**
 * Nexora AI - Embeddable Chat Widget
 *
 * Usage:
 *   <script src="https://yourapp.com/widget.js" data-agent-id="AGENT_ID" data-api-url="https://api.yourapp.com"></script>
 *
 * Vanilla JS, no build step, no dependencies — safe to load on any
 * third-party website. Talks to the public /api/v1/widget/* endpoints,
 * which are unauthenticated and CORS-open by design (see apps/api/main.py).
 */
(function () {
  var currentScript = document.currentScript;
  var agentId = currentScript.getAttribute('data-agent-id');
  var apiUrl = (currentScript.getAttribute('data-api-url') || 'http://localhost:8000').replace(/\/$/, '');
  var primaryColor = currentScript.getAttribute('data-color') || '#4f46e5';

  if (!agentId) {
    console.error('[Nexora Widget] Missing required data-agent-id attribute.');
    return;
  }

  var VISITOR_KEY = 'nexora_widget_visitor_id';
  var visitorId = null;
  try {
    visitorId = localStorage.getItem(VISITOR_KEY);
    if (!visitorId) {
      visitorId = 'visitor-' + Math.random().toString(36).slice(2) + Date.now().toString(36);
      localStorage.setItem(VISITOR_KEY, visitorId);
    }
  } catch (e) {
    visitorId = 'visitor-' + Math.random().toString(36).slice(2) + Date.now().toString(36);
  }

  var state = { conversationId: null, open: false, agentName: 'Assistant', socket: null };

  var style = document.createElement('style');
  style.textContent =
    '.nexora-widget-bubble{position:fixed;bottom:20px;right:20px;width:56px;height:56px;border-radius:50%;' +
    'background:' + primaryColor + ';box-shadow:0 8px 24px rgba(0,0,0,.2);cursor:pointer;z-index:2147483000;' +
    'display:flex;align-items:center;justify-content:center;border:none;transition:transform .15s ease}' +
    '.nexora-widget-bubble:hover{transform:scale(1.06)}' +
    '.nexora-widget-panel{position:fixed;bottom:88px;right:20px;width:360px;max-width:calc(100vw - 40px);' +
    'height:520px;max-height:calc(100vh - 120px);background:#fff;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.2);' +
    'display:flex;flex-direction:column;overflow:hidden;z-index:2147483000;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}' +
    '.nexora-widget-header{background:' + primaryColor + ';color:#fff;padding:16px;font-weight:600}' +
    '.nexora-widget-messages{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:10px;background:#f8f8fb}' +
    '.nexora-widget-msg{max-width:80%;padding:8px 12px;border-radius:14px;font-size:14px;line-height:1.4;white-space:pre-wrap}' +
    '.nexora-widget-msg.customer{align-self:flex-end;background:' + primaryColor + ';color:#fff;border-bottom-right-radius:4px}' +
    '.nexora-widget-msg.ai,.nexora-widget-msg.human{align-self:flex-start;background:#fff;color:#111;border:1px solid #e5e5ea;border-bottom-left-radius:4px}' +
    '.nexora-widget-inputrow{display:flex;gap:8px;padding:12px;border-top:1px solid #eee;background:#fff}' +
    '.nexora-widget-input{flex:1;border:1px solid #ddd;border-radius:10px;padding:10px 12px;font-size:14px;outline:none;resize:none;font-family:inherit}' +
    '.nexora-widget-send{background:' + primaryColor + ';color:#fff;border:none;border-radius:10px;padding:0 16px;cursor:pointer;font-weight:600;font-size:14px}' +
    '.nexora-widget-send:disabled{opacity:.5;cursor:default}' +
    '.nexora-widget-typing{align-self:flex-start;font-size:12px;color:#888;padding-left:4px}';
  document.head.appendChild(style);

  var bubble = document.createElement('button');
  bubble.className = 'nexora-widget-bubble';
  bubble.setAttribute('aria-label', 'Open chat');
  bubble.innerHTML =
    '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>' +
    '</svg>';

  var panel = document.createElement('div');
  panel.className = 'nexora-widget-panel';
  panel.style.display = 'none';
  panel.innerHTML =
    '<div class="nexora-widget-header"><span class="nexora-widget-title">Chat with us</span></div>' +
    '<div class="nexora-widget-messages"></div>' +
    '<div class="nexora-widget-inputrow">' +
    '<textarea class="nexora-widget-input" rows="1" placeholder="Type a message..."></textarea>' +
    '<button class="nexora-widget-send">Send</button>' +
    '</div>';

  document.body.appendChild(bubble);
  document.body.appendChild(panel);

  var messagesEl = panel.querySelector('.nexora-widget-messages');
  var inputEl = panel.querySelector('.nexora-widget-input');
  var sendBtn = panel.querySelector('.nexora-widget-send');
  var titleEl = panel.querySelector('.nexora-widget-title');

  function api(path, options) {
    return fetch(apiUrl + '/api/v1/widget' + path, Object.assign({
      headers: { 'Content-Type': 'application/json' },
    }, options)).then(function (res) {
      if (!res.ok) throw new Error('Request failed');
      return res.json();
    });
  }

  function renderMessage(msg) {
    var el = document.createElement('div');
    el.className = 'nexora-widget-msg ' + msg.sender_type.toLowerCase();
    el.textContent = msg.content;
    messagesEl.appendChild(el);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function setTyping(on) {
    var existing = messagesEl.querySelector('.nexora-widget-typing');
    if (on && !existing) {
      var el = document.createElement('div');
      el.className = 'nexora-widget-typing';
      el.textContent = state.agentName + ' is typing...';
      messagesEl.appendChild(el);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    } else if (!on && existing) {
      existing.remove();
    }
  }

  function connectSocket() {
    if (!state.conversationId || state.socket) return;
    var wsUrl = apiUrl.replace(/^http/, 'ws') + '/api/v1/ws/conversation/' + state.conversationId;
    try {
      state.socket = new WebSocket(wsUrl);
      state.socket.onmessage = function (evt) {
        try {
          var payload = JSON.parse(evt.data);
          if (payload.event === 'message.created' && payload.data && payload.data.message) {
            var msg = payload.data.message;
            if (msg.sender_type !== 'CUSTOMER') {
              setTyping(false);
              renderMessage(msg);
            }
          }
        } catch (e) {}
      };
    } catch (e) {
      // WebSocket unavailable; the widget still works via request/response.
    }
  }

  function ensureSession() {
    if (state.conversationId) return Promise.resolve();
    return api('/' + agentId + '/config').then(function (config) {
      state.agentName = config.agent_name;
      titleEl.textContent = 'Chat with ' + config.agent_name;
      return api('/' + agentId + '/session', {
        method: 'POST',
        body: JSON.stringify({ visitor_id: visitorId }),
      });
    }).then(function (session) {
      state.conversationId = session.conversation_id;
      connectSocket();
      return api('/' + agentId + '/conversations/' + state.conversationId + '/messages');
    }).then(function (history) {
      if (history.length === 0) {
        renderMessage({ sender_type: 'AI', content: 'Hi! How can I help you today?' });
      } else {
        history.forEach(renderMessage);
      }
    }).catch(function () {
      renderMessage({ sender_type: 'AI', content: 'Sorry, chat is unavailable right now.' });
    });
  }

  function sendMessage() {
    var text = inputEl.value.trim();
    if (!text || !state.conversationId) return;
    inputEl.value = '';
    sendBtn.disabled = true;
    renderMessage({ sender_type: 'CUSTOMER', content: text });
    setTyping(true);

    api('/' + agentId + '/conversations/' + state.conversationId + '/messages', {
      method: 'POST',
      body: JSON.stringify({ content: text }),
    }).then(function (messages) {
      setTyping(false);
      // The customer message already rendered optimistically above; only
      // render the AI/human reply(ies) that follow it.
      messages.slice(1).forEach(renderMessage);
    }).catch(function () {
      setTyping(false);
      renderMessage({ sender_type: 'AI', content: "Sorry, I couldn't send that. Please try again." });
    }).finally(function () {
      sendBtn.disabled = false;
    });
  }

  bubble.addEventListener('click', function () {
    state.open = !state.open;
    panel.style.display = state.open ? 'flex' : 'none';
    if (state.open) {
      ensureSession();
      inputEl.focus();
    }
  });

  sendBtn.addEventListener('click', sendMessage);
  inputEl.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });
})();
