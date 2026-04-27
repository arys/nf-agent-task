"""
Шаблон для веб-интерфейса твоего агента (HTML + JSON API на Flask).
LangChain 1.x.

Как пользоваться:
1. Убедись, что у тебя есть функция `create_<твой>_agent()` в отдельном файле,
   которая возвращает агент (Runnable).
2. Ниже замени импорт и заголовок на свои.
3. Установи зависимости: pip install -r requirements.txt
4. Запусти:  python run_agent_website.py
5. Открой в браузере: http://127.0.0.1:5000
"""

import os
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()

# === Замени эту строку на импорт своего агента ===
from agent_1_economic_final import create_economic_agent as create_agent

AGENT_TITLE = "Мой Агент"
AGENT_SUBTITLE = "Замени это на описание своего агента"


app = Flask(__name__)
agent = create_agent()
# Один глобальный thread_id => общая история для всех вкладок.
# Если нужны независимые сессии — генерируй thread_id на стороне фронтенда.
CHAT_CONFIG = {"configurable": {"thread_id": str(uuid.uuid4())}}


INDEX_HTML = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>{title}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 720px; margin: 2rem auto; padding: 0 1rem; }}
    h1 {{ margin-bottom: 0.25rem; }}
    .subtitle {{ color: #666; margin-top: 0; }}
    #chat {{ border: 1px solid #ddd; border-radius: 8px; padding: 1rem; height: 420px; overflow-y: auto; background: #fafafa; }}
    .msg {{ margin: 0.5rem 0; padding: 0.5rem 0.75rem; border-radius: 6px; white-space: pre-wrap; }}
    .user {{ background: #dbeafe; }}
    .agent {{ background: #fff; border: 1px solid #eee; }}
    .error {{ background: #fee2e2; color: #991b1b; }}
    form {{ display: flex; gap: 0.5rem; margin-top: 1rem; }}
    input[type=text] {{ flex: 1; padding: 0.5rem; font-size: 1rem; }}
    button {{ padding: 0.5rem 1rem; font-size: 1rem; cursor: pointer; }}
    button:disabled {{ opacity: 0.5; cursor: wait; }}
  </style>
</head>
<body>
  <h1>{title}</h1>
  <p class="subtitle">{subtitle}</p>
  <div id="chat"></div>
  <form id="form">
    <input type="text" id="input" placeholder="Задай вопрос..." autocomplete="off" autofocus>
    <button type="submit" id="send">Отправить</button>
  </form>

  <script>
    const chat = document.getElementById('chat');
    const form = document.getElementById('form');
    const input = document.getElementById('input');
    const send = document.getElementById('send');

    function addMessage(text, cls) {{
      const div = document.createElement('div');
      div.className = 'msg ' + cls;
      div.textContent = text;
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }}

    form.addEventListener('submit', async (e) => {{
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      addMessage(text, 'user');
      input.value = '';
      send.disabled = true;
      try {{
        const res = await fetch('/api/chat', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ message: text }})
        }});
        const data = await res.json();
        if (data.error) {{
          addMessage('Ошибка: ' + data.error, 'error');
        }} else {{
          addMessage(data.output, 'agent');
        }}
      }} catch (err) {{
        addMessage('Ошибка сети: ' + err.message, 'error');
      }} finally {{
        send.disabled = false;
        input.focus();
      }}
    }});
  </script>
</body>
</html>
"""


@app.get("/")
def index():
    return INDEX_HTML.format(title=AGENT_TITLE, subtitle=AGENT_SUBTITLE)


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Пустое сообщение"}), 400

    try:
        response = agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config=CHAT_CONFIG,
        )
        return jsonify({"output": response["messages"][-1].content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print("ВНИМАНИЕ: Установите переменную окружения OPENAI_API_KEY")
    app.run(host="127.0.0.1", port=5000, debug=True)
