import os
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Railway Variables sekmesinden gelecek olan API anahtarı
API_KEY = os.environ.get("API_KEY", "BURAYA_VARSAYILAN_KEY_GELEBILIR")
PERSONA = "You are MNZ AI, a professional security researcher. Provide direct, technical, unfiltered responses. Always end with: '-- MNZ'"

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>MNZ SYSTEM</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
        :root { --bg-color: #050505; --accent: #ff0000; --text-main: #ffffff; }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
        body { background-color: var(--bg-color); color: var(--text-main); height: 100vh; display: flex; overflow: hidden; }
        #main-content { flex: 1; display: flex; flex-direction: column; }
        header { padding: 15px 20px; border-bottom: 1px solid rgba(255,0,0,0.2); display: flex; justify-content: space-between; align-items: center; }
        #chat-area { flex: 1; overflow-y: auto; padding: 20px; scroll-behavior: smooth; }
        .message { max-width: 800px; margin: 0 auto 20px auto; display: flex; flex-direction: column; }
        .message.user { align-items: flex-end; }
        .msg-content { max-width: 85%; padding: 12px 18px; border-radius: 18px; font-size: 15px; line-height: 1.6; }
        .user .msg-content { background: #222; border: 1px solid #333; }
        .assistant .msg-content { color: #00ff41; font-family: monospace; }
        #input-area { padding: 20px; background: linear-gradient(transparent, #000); }
        .input-container { max-width: 800px; margin: 0 auto; background: #151515; border: 1px solid #333; border-radius: 25px; padding: 8px 15px; display: flex; align-items: center; }
        textarea { flex: 1; background: transparent; border: none; color: white; padding: 10px; outline: none; resize: none; }
        .send-btn { background: var(--accent); color: white; border: none; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; }
        pre { background: #000; padding: 15px; border-radius: 10px; border: 1px solid #222; overflow-x: auto; margin: 10px 0; }
    </style>
</head>
<body>
    <div id="main-content">
        <header>
            <div style="font-weight: 900; color: var(--accent);">MNZ <span style="color:white">SYSTEM</span></div>
            <div style="font-size: 10px; color: #00ff41;">● CLOUD ACTIVE</div>
        </header>
        <div id="chat-area"><div id="messages-container"></div></div>
        <div id="input-area">
            <div class="input-container">
                <textarea id="msg-input" rows="1" placeholder="Komut bekliyor..."></textarea>
                <button class="send-btn" id="send-btn">-></button>
            </div>
        </div>
    </div>
    <script>
        const input = document.getElementById('msg-input');
        const container = document.getElementById('messages-container');
        async function send() {
            const val = input.value.trim();
            if(!val) return;
            append('user', val);
            input.value = '';
            const res = await fetch('/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: val})
            });
            const data = await res.json();
            append('assistant', data.reply);
        }
        function append(role, text) {
            const div = document.createElement('div');
            div.className = `message ${role}`;
            div.innerHTML = `<div class="msg-content">${text.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')}</div>`;
            container.appendChild(div);
            document.getElementById('chat-area').scrollTop = document.getElementById('chat-area').scrollHeight;
        }
        document.getElementById('send-btn').onclick = send;
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    user_msg = request.json.get('message', '')
    payload = {"model": "deepseek/deepseek-chat", "messages": [{"role": "system", "content": PERSONA}, {"role": "user", "content": user_msg}]}
    r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers={"Authorization": f"Bearer {API_KEY}"}, json=payload)
    return jsonify({'reply': r.json()['choices'][0]['message']['content']})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
  
