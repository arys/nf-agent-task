"""
Шаблон твоего собственного агента (LangChain 1.x).

Что нужно сделать:
1. Замени тело `my_tool` на реальную логику (запрос к API, вычисления и т.п.).
2. Добавь ещё инструменты по аналогии — просто новые функции с `@tool`.
3. Перепиши `SYSTEM_PROMPT` под свою задачу.
4. Запусти через `run_agent_interactive.py` или `run_agent_website.py`:
       from my_agent import create_my_agent as create_agent
"""

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver


# ====== TOOLS ======

@tool
def my_tool(query: str) -> str:
    """
    Кратко опиши, что делает инструмент — модель читает этот docstring,
    чтобы решить, когда его вызвать.

    Args:
        query: Что именно передаёт пользователь.

    Returns:
        Строка-ответ, который увидит модель.
    """
    # TODO: заменить на реальную логику
    return f"Пустой инструмент получил запрос: {query!r}"


# ====== СОЗДАНИЕ АГЕНТА ======

SYSTEM_PROMPT = """Ты — полезный ассистент.

TODO: опиши роль агента, какие у него возможности и стиль ответов.
Перечисли, когда использовать каждый инструмент."""


def create_my_agent():
    """Создать твоего агента (LangChain 1.x / LangGraph)."""

    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    tools = [
        my_tool,
        # TODO: добавь сюда свои инструменты
    ]

    checkpointer = InMemorySaver()

    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
