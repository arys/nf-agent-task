# nf-agent-task — LangChain 1.x

Та же связка агентов, что и в корне репозитория, но переписанная под **LangChain 1.x** + **LangGraph**. Старая версия (LangChain 0.3.x) лежит на уровень выше и работать продолжает — этот пакет полностью независимый.

## Что изменилось по сравнению со старой версией

| Старое (LangChain 0.3.x)                                          | Новое (LangChain 1.x)                                                                  |
| ----------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `AgentExecutor` + `create_openai_tools_agent`                     | `langchain.agents.create_agent`                                                        |
| `from langchain.tools import tool`                                | `from langchain_core.tools import tool`                                                |
| `ConversationSummaryBufferMemory`                                 | `langgraph.checkpoint.memory.InMemorySaver` через `thread_id`                          |
| Ручная сборка `ChatPromptTemplate` + `MessagesPlaceholder`        | Параметр `system_prompt=...` в `create_agent`                                          |
| `agent.invoke({"input": "..."}) → {"output": "..."}`              | `agent.invoke({"messages": [...]}, config={"configurable": {"thread_id": ...}}) → {"messages": [...]}` |

Логика инструментов (World Bank API, OpenWeatherMap, NewsAPI) и системные промпты сохранены 1-в-1.

## Что понадобится

- Python 3.10+ ([python.org/downloads](https://www.python.org/downloads/))
- OpenAI API ключ ([platform.openai.com/api-keys](https://platform.openai.com/api-keys))
- (опц.) `OPENWEATHER_API_KEY` для агента 2 ([openweathermap.org/api](https://openweathermap.org/api))
- (опц.) `NEWS_API_KEY` для агента 3 ([newsapi.org/register](https://newsapi.org/register))

## 1. Перейти в папку

```bash
cd new-langchain
```

## 2. Создать виртуальное окружение (отдельное от корневого!)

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

После активации в начале строки появится `(venv)`.

## 3. Установить зависимости

```bash
pip install -r requirements.txt
```

Ставится `langchain>=1.0`, `langchain-openai>=1.0`, `langgraph>=1.0` и сопутствующее.

## 4. Прокинуть API ключи

Создай `.env` в `new-langchain/`:

```
OPENAI_API_KEY=sk-...
OPENWEATHER_API_KEY=...        # опционально
NEWS_API_KEY=...               # опционально
```

Можно просто скопировать `.env` из корня проекта:

```bash
cp ../.env .
```

## 5. Запустить

**Один из готовых агентов в терминале:**

```bash
python run_agent_all.py 1        # Экономический Аналитик (World Bank)
python run_agent_all.py 2        # Погодный Помощник (OpenWeatherMap)
python run_agent_all.py 3        # Новостной Агрегатор (NewsAPI)
python run_agent_all.py          # интерактивный выбор
```

**Свой агент через шаблон:**

```bash
python run_agent_interactive.py
```

По умолчанию импортирует `my_agent.py`. Для выхода — `exit`, `quit` или `Ctrl+C`.

**Веб-интерфейс на Flask:**

```bash
python run_agent_website.py
```

Открой [http://127.0.0.1:5000](http://127.0.0.1:5000). По умолчанию подключён экономический агент — поменяй импорт вверху файла, чтобы запустить другого.

## Как написать своего агента

Открой `my_agent.py` — это минимальный шаблон под новый API:

```python
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver


@tool
def my_tool(query: str) -> str:
    """Опиши, что делает инструмент — модель читает этот docstring."""
    return f"got: {query!r}"


def create_my_agent():
    return create_agent(
        model=ChatOpenAI(model="gpt-4o-mini", temperature=0),
        tools=[my_tool],
        system_prompt="Ты — полезный ассистент.",
        checkpointer=InMemorySaver(),
    )
```

Дальше:

1. Замени тело `my_tool` на реальный запрос/вычисление и допиши ещё `@tool`-функций.
2. Перепиши `system_prompt` под свою роль.
3. Импорт в `run_agent_interactive.py` уже указывает на `my_agent.create_my_agent` — больше ничего менять не нужно.

## Как вызывать агента из своего кода

```python
import uuid
from my_agent import create_my_agent

agent = create_my_agent()
config = {"configurable": {"thread_id": str(uuid.uuid4())}}

response = agent.invoke(
    {"messages": [{"role": "user", "content": "Привет!"}]},
    config=config,
)
print(response["messages"][-1].content)
```

`thread_id` — это идентификатор диалога. Если передавать один и тот же `thread_id` между вызовами, агент помнит историю (через `InMemorySaver`). Новый `thread_id` = новая чистая сессия.

## Частые проблемы

- **`ModuleNotFoundError: langchain.agents has no attribute create_agent`** — стоит старый `langchain<1.0`. Проверь, что активирован venv именно из `new-langchain/`, и переустанови: `pip install -r requirements.txt --upgrade`.
- **`ВНИМАНИЕ: Установите переменную окружения OPENAI_API_KEY`** — нет файла `.env` или ключ пустой. См. шаг 4.
- **`AuthenticationError` от OpenAI** — ключ неверный или нет кредитов на аккаунте.
- **Используется `demo`-ключ для weather/news** — это нормально, ставь свой ключ в `.env`, чтобы убрать ограничения.

## Список файлов

| Файл                            | Что делает                                                |
| ------------------------------- | --------------------------------------------------------- |
| `agent_1_economic_final.py`     | Экономический агент (5 инструментов, World Bank API)      |
| `agent_2_weather_assistant.py`  | Погодный агент (5 инструментов, OpenWeatherMap)           |
| `agent_3_news_aggregator.py`    | Новостной агент (5 инструментов, NewsAPI)                 |
| `my_agent.py`                   | Минимальный шаблон под новый API — стартовая точка        |
| `run_agent_all.py`              | CLI-лаунчер для трёх готовых агентов                      |
| `run_agent_interactive.py`      | CLI для своего агента (`my_agent.py`)                     |
| `run_agent_website.py`          | Flask-веб для своего агента                               |
| `requirements.txt`              | Зависимости (LangChain 1.x + LangGraph 1.x)               |
