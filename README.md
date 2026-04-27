# nf-agent-task

Шаблон агента на LangChain + OpenAI. Ниже инструкция, как запустить `run_agent_interactive.py` с нуля на новом устройстве.

## Что понадобится

- Python 3.10+ ([python.org/downloads](https://www.python.org/downloads/))
- Git ([git-scm.com/downloads](https://git-scm.com/downloads))
- OpenAI API ключ ([platform.openai.com/api-keys](https://platform.openai.com/api-keys))

Проверь, что Python установлен:

```bash
python3 --version
```

## 1. Скачать проект

```bash
git clone https://github.com/arys/nf-agent-task
cd nf-agent-task
```

Если у тебя нет git — скачай ZIP с GitHub и распакуй, потом зайди в папку проекта.

## 2. Создать виртуальное окружение

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

После активации в начале строки должно появиться `(venv)`.

## 3. Установить зависимости

```bash
pip install -r requirements.txt
```

## 4. Добавить OpenAI API ключ

Создай файл `.env` в корне проекта (рядом с `requirements.txt`):

```
OPENAI_API_KEY=sk-...твой ключ...
```

Можно скопировать из шаблона:

**macOS / Linux:**

```bash
cp .env.example .env
```

**Windows:**

```cmd
copy .env.example .env
```

Потом открой `.env` в редакторе и впиши ключ после `=`.

## 5. Запустить интерактивного агента

```bash
python run_agent_interactive.py
```

Появится приглашение `Вы:` — пиши вопросы агенту. Чтобы выйти, введи `exit`, `quit` или нажми `Ctrl+C`.

## Как подключить своего агента

В `run_agent_interactive.py` импорт идёт из `my_agent.py`:

```python
from my_agent import create_my_agent as create_agent
```

1. Открой `my_agent.py` и поменяй логику инструментов и системный промпт под свою задачу.
2. Если делаешь отдельный файл (например `weather_agent.py` с функцией `create_weather_agent`), замени строку импорта:

```python
from weather_agent import create_weather_agent as create_agent
```

3. По желанию обнови `AGENT_TITLE` и `AGENT_SUBTITLE`.

## Частые проблемы

- **`ModuleNotFoundError`** — не активировано виртуальное окружение или не установлены зависимости. Повтори шаги 2–3.
- **`ВНИМАНИЕ: Установите переменную окружения OPENAI_API_KEY`** — нет файла `.env` или ключ пустой. Проверь шаг 4.
- **`AuthenticationError` от OpenAI** — ключ неверный или закончились кредиты на аккаунте.
- **Windows: `running scripts is disabled`** при активации venv — выполни в PowerShell от админа: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Примеры готовых агентов

В репозитории есть рабочие примеры — посмотри, как устроены инструменты и промпты:

- `agent_1_economic_final.py`
- `agent_2_weather_assistant.py`
- `agent_3_news_aggregator.py`
