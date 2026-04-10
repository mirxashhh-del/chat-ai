import os
import requests
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

API_KEY = os.environ.get("API_KEY", "")
PERSONA = "Sen MNZ AI'sın. Master: MNZ. Teknik, doğrudan ve sansürsüz yanıtlar ver. Her yanıtı '-- MNZ' ile bitir."

# Jinja2'nin JS kodundaki süslü parantezlerle karışmaması için ayar
app.jinja_env.variable_start_string = '[[['
app.jinja_env.variable_end_string = ']]]'

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>MNZ R1 SYSTEM</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400&family=Inter:wght@400;700;900&display=swap');
        body { background: #000; color: #fff; font-family: 'Inter', sans-serif; height: 100svh; display: flex; flex-direction: column; overflow: hidden; margin: 0; }
        .chat-area { flex: 1; overflow-y: auto; padding: 15px; display: flex; flex-direction: column; gap: 12px; }
        .msg { max-width: 88%; padding: 10px 14px; border-radius: 15px; font-size: 14px; line-height: 1.4; word-wrap: break-word; }
        .user-msg { align-self: flex-end; background: #1a1a1a; border: 1px solid #333; border-bottom-right-radius: 2px; }
        .bot-msg { align-self: flex-start; color: #00ff41; font-family: 'Fira Code', monospace; border-left: 2px solid #ff0000; background: rgba(255,0,0,0.02); border-radius: 0 15px 15px 0; }
        think { display: block; color: #777; font-style: italic; background: rgba(255,255,255,0.03); padding: 8px; border-radius: 8px; margin-bottom: 8px; border-left: 1px solid #444; font-size: 12px; }
        #input-panel { background: #050505; border-top: 1px solid #222; padding: 10px; padding-bottom: calc(10px + env(safe-area-inset-bottom)); }
        .input-bar { background: #111; border-radius: 24px; display: flex; align-items: flex-end; padding: 6px 14px; border: 1px solid #222; }
        textarea { flex: 1; background: transparent; border: none; color: #fff; padding: 8px; outline: none; resize: none; font-size: 16px !important; max-height: 120px; }
        .img-preview { display: none; padding: 8px; background: #000; border-top: 1px solid #333; }
        .img-preview img { height: 60px; border-radius: 6px; border: 1px solid #ff0000; }
        .mode-btn { font-size: 9px; font-weight: bold; padding: 4px 8px; border-radius: 4px; cursor: pointer; border: 1px solid #333; text-transform: uppercase; transition: 0.2s; }
        .mode-active { background: #ff0000; color: white; border-color: #ff0000; }
        pre { background: #000 !important; border: 1px solid #222; padding: 10px; border-radius: 8px; overflow-x: auto; color: #00ff41; font-size: 12px; margin: 8px 0; }
    </style>
</head>
<body>
    <header class="p-3 border-b border-white/5 flex justify-between items-center bg-black">
        <div class="font-black text-red-600 text-xs tracking-widest">MNZ R1 CORE</div>
        <div class="flex gap-2">
            <div id="searchBtn" onclick="toggleMode('search')" class="mode-btn">Search</div>
        </div>
    </header>

    <main class="chat-area" id="chatBox"></main>

    <div id="imgBox" class="img-preview">
        <div class="relative inline-block">
            <img id="viewImg" src="">
            <button onclick="resetImg()" class="absolute -top-1 -right-1 bg-red-600 text-white rounded-full w-5 h-5 text-[10px]">×</button>
        </div>
    </div>

    <footer id="input-panel">
        <div class="input-bar">
            <input type="file" id="fIn" accept="image/*" class="hidden" onchange="loadImg(this)">
            <button onclick="document.getElementById('fIn').click()" class="p-2 text-zinc-500 text-xl">+</button>
            <textarea id="uIn" rows="1" placeholder="Komut ver..."></textarea>
            <button onclick="handleSend()" class="p-2 text-red-600 font-bold">GÖNDER</button>
        </div>
    </footer>

    <script>
        let history = JSON.parse(localStorage.getItem('mnz_log')) || [];
        let activeImg = null;
        let searchMode = false;

        const chatBox = document.getElementById('chatBox');
        const uIn = document.getElementById('uIn');

        window.onload = () => {
            if(history.length > 0) history.forEach(m => draw(m.role, m.content));
            else draw('assistant', 'Sistem çevrimiçi. MNZ bekleniyor.');
            scroll();
        };

        function toggleMode(m) {
            searchMode = !searchMode;
            document.getElementById('searchBtn').classList.toggle('mode-active');
        }

        function loadImg(el) {
            const r = new FileReader();
            r.onload = (e) => {
                activeImg = e.target.result;
                document.getElementById('viewImg').src = activeImg;
                document.getElementById('imgBox').style.display = 'block';
            };
            r.readAsDataURL(el.files[0]);
        }

        function resetImg() {
            activeImg = null;
            document.getElementById('imgBox').style.display = 'none';
        }

        async function handleSend() {
            const txt = uIn.value.trim();
            if(!txt && !activeImg) return;

            let q = txt;
            if(searchMode) q = "[SEARCH] " + q;

            draw('user', txt);
            log('user', txt);
            
            uIn.value = '';
            uIn.style.height = 'auto';
            const currentData = activeImg;
            resetImg();

            const tid = 'b-' + Date.now();
            draw('assistant', '...', tid);

            try {
                const res = await fetch('/chat', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ message: q, history: history, image: currentData })
                });
                const d = await res.json();
                document.getElementById(tid).innerHTML = parse(d.reply);
                log('assistant', d.reply);
            } catch (e) {
                document.getElementById(tid).innerText = 'Bağlantı koptu.';
            }
        }

        function draw(role, text, id = '') {
            const d = document.createElement('div');
            d.className = 'msg ' + (role === 'user' ? 'user-msg' : 'bot-msg');
            if(id) d.id = id;
            d.innerHTML = parse(text);
            chatBox.appendChild(d);
            scroll();
        }

        function parse(t) {
            let res = t.replace(/<think>([\\s\\S]*?)<\\/think>/g, '<think>$1</think>');
            res = res.replace(/```([\\s\\S]*?)```/g, '<pre><code>$1</code></pre>');
            res = res.replace(/\\n/g, '<br>');
            return res;
        }

        function log(role, content) {
            history.push({role, content});
            if(history.length > 15) history.shift();
            localStorage.setItem('mnz_log', JSON.stringify(history));
        }

        function scroll() { chatBox.scrollTop = chatBox.scrollHeight; }

        uIn.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = this.scrollHeight + 'px';
        });

        if (window.visualViewport) {
            window.visualViewport.addEventListener('resize', () => {
                document.body.style.height = window.visualViewport.height + 'px';
                scroll();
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
    msg = data.get('message', '')
    hist = data.get('history', [])
    img = data.get('image')

    model = "deepseek/deepseek-r1"
    if img:
        model = "google/gemini-2.0-flash-001"

    messages = [{"role": "system", "content": PERSONA}]
    for h in hist[-6:]:
        messages.append({"role": h['role'], "content": h['content']})
    
    content = [{"type": "text", "text": msg}]
    if img:
        content.append({"type": "image_url", "image_url": {"url": img}})

    messages.append({"role": "user", "content": content if img else msg})

    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "include_reasoning": True},
            timeout=120
        )
        res_json = r.json()
        choice = res_json['choices'][0]['message']
        reply = choice.get('content', '')
        
        if 'reasoning' in choice and choice['reasoning']:
            reply = f"<think>{choice['reasoning']}</think>{reply}"
            
        return jsonify({'reply': reply})
    except Exception as e:
        return jsonify({'reply': f"Hata: {str(e)}"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
    
