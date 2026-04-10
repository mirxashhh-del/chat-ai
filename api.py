import os
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Railway Variables
API_KEY = os.environ.get("API_KEY", "")
PERSONA = "You are MNZ AI, a professional security researcher. Provide direct, technical responses. Master: MNZ. Always end with: '-- MNZ'"

# JS içindeki ${} çakışmasını önlemek için tasarımı optimize ettim
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>MNZ SYSTEM CLOUD</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Inter:wght@400;700;900&display=swap');
        
        body { 
            background-color: #050505; 
            color: #e2e2e2; 
            font-family: 'Inter', sans-serif; 
            height: 100svh; 
            display: flex; 
            flex-direction: column; 
            margin: 0;
            overflow: hidden;
        }

        /* Scanline Effect */
        body::before {
            content: " ";
            display: block;
            position: absolute;
            top: 0; left: 0; bottom: 0; right: 0;
            background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), 
                        linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
            z-index: 2;
            background-size: 100% 2px, 3px 100%;
            pointer-events: none;
        }

        .chat-container { 
            flex: 1; 
            overflow-y: auto; 
            padding: 20px; 
            display: flex; 
            flex-direction: column;
            gap: 20px;
            z-index: 1;
        }

        .msg { position: relative; max-width: 90%; animation: fadeIn 0.3s ease; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(5px); } to { opacity: 1; transform: translateY(0); } }

        .user-msg { 
            align-self: flex-end; 
            background: #111; 
            border: 1px solid #333; 
            padding: 12px 18px; 
            border-radius: 20px 20px 4px 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.5);
            font-size: 14px;
        }

        .bot-msg { 
            align-self: flex-start; 
            color: #00ff41; 
            font-family: 'Fira Code', monospace; 
            border-left: 2px solid #ff0000;
            padding-left: 15px;
            background: rgba(255, 0, 0, 0.03);
            width: 100%;
            font-size: 14px;
            line-height: 1.6;
        }

        #input-area { 
            background: #000;
            border-top: 1px solid #1a1a1a;
            padding: 15px;
            padding-bottom: calc(15px + env(safe-area-inset-bottom));
            z-index: 10;
        }

        .input-box {
            max-width: 900px;
            margin: 0 auto;
            background: #0f0f0f;
            border: 1px solid #222;
            border-radius: 25px;
            display: flex;
            align-items: center;
            padding: 5px 15px;
            transition: border-color 0.3s;
        }

        .input-box:focus-within { border-color: #ff0000; }

        textarea {
            flex: 1;
            background: transparent;
            border: none;
            color: #fff;
            padding: 10px;
            outline: none;
            resize: none;
            font-size: 16px !important;
            max-height: 150px;
        }

        pre { 
            background: #000 !important; 
            padding: 12px; 
            border-radius: 8px; 
            border: 1px solid #1a1a1a; 
            overflow-x: auto; 
            margin: 10px 0;
            color: #00ff41;
        }
    </style>
</head>
<body>
    <header class="p-4 border-b border-white/5 flex justify-between items-center bg-black/50 backdrop-blur-md z-10">
        <div class="flex items-center gap-2">
            <div class="w-2 h-2 bg-red-600 rounded-full animate-pulse"></div>
            <div class="font-black text-white tracking-widest text-sm">MNZ CORE</div>
        </div>
        <div class="text-[10px] text-zinc-500 font-mono">ENCRYPTED CONNECTION</div>
    </header>

    <main class="chat-container" id="chatBox">
        <div class="bot-msg">Sistem hazır. Yetki doğrulandı: MNZ.</div>
    </main>

    <footer id="input-area">
        <div class="input-box">
            <textarea id="userInput" rows="1" placeholder="Komut satırı..." autocomplete="off"></textarea>
            <button onclick="send()" class="p-2 text-red-600 hover:text-white transition">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg>
            </button>
        </div>
    </footer>

    <script>
        const chatBox = document.getElementById('chatBox');
        const userInput = document.getElementById('userInput');

        // Klavye fix
        if (window.visualViewport) {
            window.visualViewport.addEventListener('resize', () => {
                document.body.style.height = window.visualViewport.height + 'px';
                chatBox.scrollTop = chatBox.scrollHeight;
            });
        }

        async function send() {
            const msg = userInput.value.trim();
            if(!msg) return;
            
            append('user', msg);
            userInput.value = '';
            userInput.style.height = 'auto';
            
            const tempId = 'id-' + Date.now();
            append('assistant', '...', tempId);

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({message: msg})
                });
                const data = await res.json();
                document.getElementById(tempId).innerHTML = formatMsg(data.reply);
            } catch (e) {
                document.getElementById(tempId).innerText = 'Bağlantı koptu.';
            }
        }

        function append(role, text, id = '') {
            const div = document.createElement('div');
            div.className = role === 'user' ? 'msg user-msg' : 'msg bot-msg';
            const innerHtml = id ? '<div id="' + id + '">' + text + '</div>' : formatMsg(text);
            div.innerHTML = role === 'assistant' && !id ? '<b>[MNZ AI]:</b><br>' + innerHtml : innerHtml;
            chatBox.appendChild(div);
            chatBox.scrollTop = chatBox.scrollHeight;
        }

        function formatMsg(text) {
            // JS tarafında string manipülasyonu yaparak ${} hatasını önlüyoruz
            let fmt = text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
            fmt = fmt.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');
            fmt = fmt.replace(/\n/g, '<br>');
            return fmt;
        }

        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight) + 'px';
        });

        userInput.addEventListener('keydown', (e) => {
            if(e.key === 'Enter' && !e.shiftKey && window.innerWidth > 768) { 
                e.preventDefault(); 
                send(); 
            }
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
    if not API_KEY:
        return jsonify({'reply': "Sistem Hatası: API_KEY eksik."})
        
    user_msg = request.json.get('message', '')
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "deepseek/deepseek-chat",
        "messages": [{"role": "system", "content": PERSONA}, {"role": "user", "content": user_msg}]
    }
    
    try:
        r = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
        return jsonify({'reply': r.json()['choices'][0]['message']['content']})
    except Exception as e:
        return jsonify({'reply': f"OpenRouter Hatası: {str(e)}"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
    
