"""
Шаблон для интерактивного запуска твоего агента (LangChain 1.x).

Как пользоваться:
1. Создай свой файл, например `my_agent.py`, в нём напиши функцию
   `create_my_agent()`, которая возвращает агент (Runnable).
2. Ниже замени импорт и вызов на свой:
       from my_agent import create_my_agent
       agent = create_my_agent()
3. Запусти:  python run_agent_interactive.py
"""

import os
import sys
import uuid

from dotenv import load_dotenv

load_dotenv()

# === Замени эту строку на импорт своего агента ===
from my_agent import create_my_agent as create_agent

AGENT_TITLE = "My Agent"
AGENT_SUBTITLE = "Замени это на описание своего агента"


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 60)
    print(AGENT_TITLE)
    print(AGENT_SUBTITLE)
    print("=" * 60)
    print("Команды: 'exit' или 'quit' для выхода\n")

    if not os.getenv("OPENAI_API_KEY"):
        print("ВНИМАНИЕ: Установите переменную окружения OPENAI_API_KEY\n")

    agent = create_agent()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    while True:
        try:
            user_input = input("Вы: ").strip()

            if user_input.lower() in ("exit", "quit", "выход"):
                print("\nДо свидания!")
                break

            if not user_input:
                continue

            print("\nАгент:")
            response = agent.invoke(
                {"messages": [{"role": "user", "content": user_input}]},
                config=config,
            )
            print(f"{response['messages'][-1].content}\n")

        except KeyboardInterrupt:
            print("\n\nДо свидания!")
            break
        except Exception as e:
            print(f"\nОшибка: {e}\n")


if __name__ == "__main__":
    main()
