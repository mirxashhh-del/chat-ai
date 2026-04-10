import os
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Railway Variables
API_KEY = os.environ.get("API_KEY", "")
PERSONA = "You are MNZ AI, a professional security researcher. Provide direct, technical responses. Master: MNZ. Always end with: '-- MNZ'"

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>MNZ SYSTEM PRO</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400&family=Inter:wght@400;700;900&display=swap');
        body { background: #000; color: #fff; font-family: 'Inter', sans-serif; height: 100svh; display: flex; flex-direction: column; overflow: hidden; margin: 0; }
        .chat-container { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 15px; }
        .msg { max-width: 85%; padding: 12px 16px; border-radius: 15px; font-size: 14px; line-height: 1.5; }
        .user-msg { align-self: flex-end; background: #222; border: 1px solid #333; border-bottom-right-radius: 4px; }
        .bot-msg { align-self: flex-start; color: #00ff41; font-family: 'Fira Code', monospace; border-left: 3px solid #ff0000; background: rgba(255,0,0,0.05); border-radius: 0 15px 15px 0; }
        #input-area { background: #0a0a0a; border-top: 1px solid #222; padding: 10px; }
        .input-box { background: #151515; border-radius: 20px; display: flex; align-items: flex-end; padding: 8px 15px; border: 1px solid #333; }
        textarea { flex: 1; background: transparent; border: none; color: #fff; padding: 8px; outline: none; resize: none; font-size: 16px !important; max-height: 120px; }
        .preview-box { display: none; padding: 10px; position: relative; }
        .preview-box img { height: 60px; border-radius: 8px; border: 1px solid #ff0000; }
        .toggle-btn { font-size: 10px; font-weight: bold; padding: 4px 8px; border-radius: 5px; cursor: pointer; border: 1px solid #333; }
        .active-mode { background: #ff0000; color: white; border-color: #ff0000; }
    </style>
</head>
<body>
    <header class="p-3 border-b border-white/5 flex justify-between items-center">
        <div class="font-black text-red-600 text-sm tracking-widest">MNZ PRO SYSTEM</div>
        <div class="flex gap-2">
            <div id="thinkBtn" onclick="toggleMode('think')" class="toggle-btn">THINKING</div>
            <div id="searchBtn" onclick="toggleMode('search')" class="toggle-btn">SEARCH</div>
        </div>
    </header>

    <main class="chat-container" id="chatBox"></main>

    <div id="previewBox" class="preview-box">
        <img id="imgPreview" src="">
        <button onclick="clearImage()" class="absolute top-0 left-16 bg-red-600 text-white rounded-full w-5 h-5 text-xs">X</button>
    </div>

    <footer id="input-area">
        <div class="input-box">
            <input type="file" id="fileInput" accept="image/*" class="hidden" onchange="handleFile(this)">
            <button onclick="document.getElementById('fileInput').click()" class="p-2 text-zinc-500">+</button>
            <textarea id="userInput" rows="1" placeholder="Komut..."></textarea>
            <button onclick="send()" class="p-2 text-red-600 font-bold">SEND</button>
        </div>
    </footer>

    <script>
        let chatHistory = JSON.parse(localStorage.getItem('mnz_history')) || [];
        let currentImgBase64 = null;
        let modes = { think: false, search: false };

        const chatBox = document.getElementById('chatBox');
        const userInput = document.getElementById('userInput');

        // Geçmişi yükle
        window.onload = () => {
            chatHistory.forEach(m => appendToUI(m.role, m.content));
            if(chatHistory.length === 0) appendToUI('assistant', 'Sistem hazır, MNZ.');
        };

        function toggleMode(m) {
            modes[m] = !modes[m];
            document.getElementById(m+'Btn').classList.toggle('active-mode');
        }

        function handleFile(input) {
            const reader = new FileReader();
            reader.onload = (e) => {
                currentImgBase64 = e.target.result;
                document.getElementById('imgPreview').src = currentImgBase64;
                document.getElementById('previewBox').style.display = 'block';
            };
            reader.readAsDataURL(input.files[0]);
        }

        function clearImage() {
            currentImgBase64 = null;
            document.getElementById('previewBox').style.display = 'none';
        }

        async function send() {
            const text = userInput.value.trim();
            if(!text && !currentImgBase64) return;

            let fullText = text;
            if(modes.think) fullText = "[THINKING MODE ACTIVE] " + fullText;
            if(modes.search) fullText = "[SEARCH ENABLED] " + fullText;

            appendToUI('user', text);
            saveToHistory('user', text);
            userInput.value = '';
            clearImage();

            const tempId = 'id-' + Date.now();
            appendToUI('assistant', '...', tempId);

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ message: fullText, history: chatHistory, image: currentImgBase64 })
                });
                const data = await res.json();
                document.getElementById(tempId).innerText = data.reply;
                saveToHistory('assistant', data.reply);
            } catch (e) {
                document.getElementById(tempId).innerText = 'Bağlantı hatası.';
            }
        }

        function appendToUI(role, content, id = '') {
            const div = document.createElement('div');
            div.className = 'msg ' + (role === 'user' ? 'user-msg' : 'bot-msg');
            if(id) div.id = id;
            div.innerText = content;
            chatBox.appendChild(div);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        function saveToHistory(role, content) {
            chatHistory.push({role, content});
            if(chatHistory.length > 20) chatHistory.shift();
            localStorage.setItem('mnz_history', JSON.stringify(chatHistory));
        }

        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_msg = data.get('message', '')
    history = data.get('history', [])
    image_data = data.get('image') # Base64 resim

    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    
    # Mesaj içeriğini oluştur (Resim varsa multi-modal)
    content = [{"type": "text", "text": user_msg}]
    if image_data:
        content.append({"type": "image_url", "image_url": {"url": image_data}})

    messages = [{"role": "system", "content": PERSONA}]
    for h in history[-10:]: # Son 10 mesajı gönder
        messages.append({"role": h['role'], "content": h['content']})
    
    messages.append({"role": "user", "content": content})

    try:
        r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json={
            "model": "google/gemini-2.0-flash-001", # Resim ve Search destekleyen model
            "messages": messages
        }, timeout=60)
        return jsonify({'reply': r.json()['choices'][0]['message']['content']})
    except Exception as e:
        return jsonify({'reply': f"Hata: {str(e)}"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
    
