let messageCount = 0;

async function loadStats() {
    const res = await fetch('/stats');
    const data = await res.json();
    document.getElementById('messageCount').innerText = `${data.total_messages} messages`;
    document.getElementById('sessionCount').innerText = `${data.total_sessions} sessions`;
    document.getElementById('avgRating').innerText = `${data.average_rating} rating`;
}

async function sendMessage() {
    const input = document.getElementById('messageInput');
    const text = input.value.trim();
    if (!text) return;

    input.value = '';
    addMessage(text, 'user');

    const typing = document.getElementById('typingIndicator');
    typing.classList.add('show');

    try {
        const res = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        const data = await res.json();
        typing.classList.remove('show');
        addMessage(data.response, 'bot', data.timestamp);
        loadStats();
    } catch {
        typing.classList.remove('show');
        addMessage("Server error 😔", 'bot');
    }
}

function addMessage(text, sender, time) {
    const container = document.getElementById('messagesContainer');
    const msg = document.createElement('div');
    msg.className = `message ${sender}`;

    msg.innerHTML = `
        <div class="message-content">
            ${text}
            <div class="message-time">${time || new Date().toLocaleTimeString()}</div>
        </div>
    `;

    container.insertBefore(msg, document.getElementById('typingIndicator'));
    container.scrollTop = container.scrollHeight;
    messageCount++;
}

function handleKeyPress(e) {
    if (e.key === 'Enter') sendMessage();
}

function sendQuickMessage(msg) {
    document.getElementById('messageInput').value = msg;
    sendMessage();
}

async function clearChat() {
    if (confirm("Clear chat?")) {
        await fetch('/clear', { method: 'POST' });
        location.reload();
    }
}

window.onload = loadStats;
