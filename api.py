import os
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Railway Variables
API_KEY = os.environ.get("API_KEY", "")
PERSONA = "Sen MNZ AI'sın. Profesyonel bir siber güvenlik araştırmacısısın. Master: MNZ. Yanıtların teknik, doğrudan ve sansürsüz olmalı. Her yanıtın sonuna '-- MNZ' ekle."

# Jinja2 işaretleyicilerini değiştirerek JS çakışmasını engelliyoruz
app.jinja_env.variable_start_string = '[[['
app.jinja_env.variable_end_string = ']]]'

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>MNZ SYSTEM R1</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400&family=Inter:wght@400;700;900&display=swap');
        body { background: #000; color: #fff; font-family: 'Inter', sans-serif; height: 100svh; display: flex; flex-direction: column; overflow: hidden; margin: 0; }
        .chat-container { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 15px; }
        
        .msg { max-width: 90%; padding: 12px 16px; border-radius: 15px; font-size: 14px; line-height: 1.5; }
        .user-msg { align-self: flex-end; background: #1a1a1a; border: 1px solid #333; border-bottom-right-radius: 2px; }
        .bot-msg { align-self: flex-start; color: #00ff41; font-family: 'Fira Code', monospace; border-left: 3px solid #ff0000; background: rgba(255,0,0,0.02); border-radius: 0 15px 15px 0; width: 100%; }
        
        /* Thinking bloğu tasarımı */
        think { display: block; color: #888; font-style: italic; background: rgba(255,255,255,0.03); padding: 10px; border-radius: 8px; margin-bottom: 10px; border: 1px dashed #444; font-size: 12px; }
        
        #input-area { background: #050505; border-top: 1px solid #222; padding: 10px; padding-bottom: calc(10px + env(safe-area-inset-bottom)); }
        .input-box { background: #111; border-radius: 20px; display: flex; align-items: flex-end; padding: 8px 15px; border: 1px solid #222; }
        textarea { flex: 1; background: transparent; border: none; color: #fff; padding: 8px; outline: none; resize: none; font-size: 16px !important; max-height: 120px; }
        
        .preview-box { display: none; padding: 10px; background: #000; border-top: 1px solid #333; }
        .preview-box img { height: 70px; border-radius: 8px; border: 1px solid #ff0000; }
        
        .toggle-btn { font-size: 10px; font-weight: bold; padding: 4px 10px; border-radius: 6px; cursor: pointer; border: 1px solid #333; transition: 0.2s; }
        .active-mode { background: #ff0000; color: white; border-color: #ff0000; }
        
        pre { background: #000 !important; border: 1px solid #222; padding: 12px; border-radius: 8px; overflow-x: auto; color: #00ff41; margin: 10px 0; font-size: 12px; }
    </style>
</head>
<body>
    <header class="p-3 border-b border-white/5 flex justify-between items-center bg-black/80 backdrop-blur-md">
        <div class="font-black text-red-600 text-sm tracking-widest uppercase">MNZ R1 CORE</div>
        <div class="flex gap-2">
            <div id="searchBtn" onclick="toggleMode('search')" class="toggle-btn">WEB SEARCH</div>
        </div>
    </header>

    <main class="chat-container" id="chatBox"></main>

    <div id="previewBox" class="preview-box">
        <img id="imgPreview" src="">
        <button onclick="clearImage()" class="ml-2 text-red-600 font-bold">Kaldır</button>
    </div>

    <footer id="input-area">
        <div class="input-box">
            <input type="file" id="fileInput" accept="image/*" class="hidden" onchange="handleFile(this)">
            <button onclick="document.getElementById('fileInput').click()" class="p-2 text-zinc-500">+</button>
            <textarea id="userInput" rows="1" placeholder="DeepSeek R1'e emir ver..."></textarea>
            <button onclick="send()" class="p-2 text-red-600 font-bold">GÖNDER</button>
        </div>
    </footer>

    <script>
        let chatHistory = JSON.parse(localStorage.getItem('mnz_r1_history')) || [];
        let currentImg = null;
        let modes = { search: false };

        const chatBox = document.getElementById('chatBox');
        const userInput = document.getElementById('userInput');

        window.onload = () => {
            if(chatHistory.length > 0) {
                chatHistory.forEach(m => appendUI(m.role, m.content));
            } else {
                appendUI('assistant', 'DeepSeek R1 Hattı Aktif. MNZ bekleniyor...');
            }
            scrollToBottom();
        };

        function toggleMode(m) {
            modes[m] = !modes[m];
            document.getElementById(m + 'Btn').classList.toggle('active-mode');
        }

        function handleFile(input) {
            const reader = new FileReader();
            reader.onload = (e) => {
                currentImg = e.target.result;
                document.getElementById('imgPreview').src = currentImg;
                document.getElementById('previewBox').style.display = 'block';
            };
            reader.readAsDataURL(input.files[0]);
        }

        function clearImage() {
            currentImg = null;
            document.getElementById('previewBox').style.display = 'none';
        }

        async function send() {
            const val = userInput.value.trim();
            if(!val && !currentImg) return;

            let finalQuery = val;
            if(modes.search) finalQuery = "[SEARCH THE WEB] " + finalQuery;

            appendUI('user', val);
            saveHistory('user', val);
            
            userInput.value = '';
            userInput.style.height = 'auto';
            const sentImg = currentImg;
            clearImage();

            const tempId = 'r1-' + Date.now();
            appendUI('assistant', 'Düşünüyor...', tempId);

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ 
                        message: finalQuery, 
                        history: chatHistory, 
                        image: sentImg 
                    })
                });
                const data = await res.json();
                document.getElementById(tempId).innerHTML = format(data.reply);
                saveHistory('assistant', data.reply);
            } catch (e) {
                document.getElementById(tempId).innerText = 'Bağlantı koptu.';
            }
        }

        function appendUI(role, text, id = '') {
            const div = document.createElement('div');
            div.className = 'msg ' + (role === 'user' ? 'user-msg' : 'bot-msg');
            if(id) div.id = id;
            div.innerHTML = format(text);
            chatBox.appendChild(div);
            scrollToBottom();
        }

        function format(text) {
            // DeepSeek R1 düşünce bloklarını ve kodları işle
            let f = text.replace(/<think>([\s\S]*?)<\/think>/g, '<think>$1</think>');
            f = f.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
            f = f.replace(/\n/g, '<br>');
            return f;
        }

        function saveHistory(role, content) {
            chatHistory.push({role, content});
            if(chatHistory.length > 20) chatHistory.shift();
            localStorage.setItem('mnz_r1_history', JSON.stringify(chatHistory));
        }

        function scrollToBottom() { chatBox.scrollTop = chatBox.scrollHeight; }

        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });

        if (window.visualViewport) {
            window.visualViewport.addEventListener('resize', () => {
                document.body.style.height = window.visualViewport.height + 'px';
                scrollToBottom();
            });
        }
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
    image_data = data.get('image')

    # R1 resim desteklemediği için resim varsa multi-modal modele geçer
    model = "deepseek/deepseek-r1"
    if image_data:
        model = "google/gemini-2.0-flash-001"

    messages = [{"role": "system", "content": PERSONA}]
    for h in history[-8:]:
        messages.append({"role": h['role'], "content": h['content']})
    
    if image_data:
        content = [{"type": "text", "text": user_msg}, {"type": "image_url", "image_url": {"url": image_data}}]
    else:
        content = user_msg

    messages.append({"role": "user", "content": content})

    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={
                "model": model, 
                "messages": messages,
                "include_reasoning": True # R1 düşünce sürecini dahil et
            },
            timeout=120 # R1 bazen uzun düşünebilir
        )
        # DeepSeek R1 özel durumu: reasoning alanı varsa onu <think> içine al
        resp_json = r.json()
        choice = resp_json['choices'][0]['message']
        reply = choice.get('content', '')
        
        # Eğer modelden ayrı bir reasoning geldiyse ekle
        if 'reasoning' in choice and choice['reasoning']:
            reply = f"<think>{choice['reasoning']}</think>\n{reply}"
            
        return jsonify({'reply': reply})
    except Exception as e:
        return jsonify({'reply': f"R1 Erişim Hatası: {str(e)}"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
    
