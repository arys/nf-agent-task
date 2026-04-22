"""
Шаблон твоего собственного агента.

Что нужно сделать:
1. Замени тело `my_tool` на реальную логику (запрос к API, вычисления и т.п.).
2. Добавь ещё инструменты по аналогии — просто новые функции с `@tool`.
3. Перепиши `system_prompt` под свою задачу.
4. Запусти через `run_agent_interactive.py` или `run_agent_website.py`:
       from my_agent import create_my_agent as create_agent
"""

from typing import Optional

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import tool
from langchain.memory import ConversationSummaryBufferMemory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder


# ====== TOOLS (Инструменты) ======

@tool
def my_tool(query: str) -> str:
    """
    Кратко опиши, что делает инструмент — модель читает этот docstring,
    чтобы решить, когда его вызвать.

    Args:
        query: Что именно передаёт пользователь

    Returns:
        Строка-ответ, который увидит модель
    """
    # TODO: заменить на реальную логику
    return f"Пустой инструмент получил запрос: {query!r}"


# ====== СОЗДАНИЕ АГЕНТА ======

def create_my_agent():
    """Создать твоего агента."""

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    tools = [
        my_tool,
        # TODO: добавь сюда свои инструменты
    ]

    memory = ConversationSummaryBufferMemory(
        llm=llm,
        memory_key="chat_history",
        return_messages=True,
        max_token_limit=200,
    )

    system_prompt = """Ты — полезный ассистент.

TODO: опиши роль агента, какие у него возможности и стиль ответов.
Перечисли, когда использовать каждый инструмент."""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent = create_openai_tools_agent(llm, tools, prompt)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True,
    )
