"""
Общая точка входа для всех агентов (LangChain 1.x).

Использование:
    python run_agent_all.py 1             # Экономический Аналитик
    python run_agent_all.py weather       # Погодный Помощник
    python run_agent_all.py news          # Новостной Агрегатор
    python run_agent_all.py               # интерактивный выбор
"""

import argparse
import os
import sys
import uuid

from dotenv import load_dotenv

load_dotenv()

from agent_1_economic_final import create_economic_agent
from agent_2_weather_assistant import create_weather_agent
from agent_3_news_aggregator import create_news_agent


def _weather_preflight() -> str | None:
    if os.getenv("OPENWEATHER_API_KEY", "demo") == "demo":
        return (
            "ВНИМАНИЕ: Используется demo-ключ (ограниченная функциональность)\n"
            "Установите переменную OPENWEATHER_API_KEY для полного доступа"
        )
    return None


def _news_preflight() -> str | None:
    if os.getenv("NEWS_API_KEY", "demo") == "demo":
        return (
            "ВНИМАНИЕ: Используется demo-ключ (ограниченная функциональность)\n"
            "Установите переменную NEWS_API_KEY для полного доступа\n"
            "Получить ключ: https://newsapi.org/register"
        )
    return None


AGENTS = {
    "economic": {
        "aliases": ("1", "econ", "economic"),
        "title": "Экономический Аналитик",
        "subtitle": "Данные: World Bank API",
        "builder": create_economic_agent,
        "preflight": None,
    },
    "weather": {
        "aliases": ("2", "weather"),
        "title": "Погодный Помощник",
        "subtitle": "Данные: OpenWeatherMap API",
        "builder": create_weather_agent,
        "preflight": _weather_preflight,
    },
    "news": {
        "aliases": ("3", "news"),
        "title": "Новостной Агрегатор",
        "subtitle": "Данные: NewsAPI",
        "builder": create_news_agent,
        "preflight": _news_preflight,
    },
}


def _resolve_agent(selector: str) -> dict:
    selector = selector.lower().strip()
    for config in AGENTS.values():
        if selector in config["aliases"]:
            return config
    raise SystemExit(
        f"Неизвестный агент: {selector!r}. Доступные: "
        + ", ".join(sorted(cfg["aliases"][0] for cfg in AGENTS.values()))
    )


def _prompt_for_agent() -> dict:
    print("Выберите агента:")
    for idx, (key, cfg) in enumerate(AGENTS.items(), 1):
        print(f"  {idx}. {cfg['title']} ({key})")
    choice = input("Ввод: ").strip()
    return _resolve_agent(choice)


def interactive_mode(agent_config: dict) -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")

    print("=" * 60)
    print(agent_config["title"])
    print(agent_config["subtitle"])
    print("=" * 60)
    print("Команды: 'exit' или 'quit' для выхода\n")

    if not os.getenv("OPENAI_API_KEY"):
        print("ВНИМАНИЕ: Установите переменную окружения OPENAI_API_KEY\n")

    preflight = agent_config["preflight"]
    if preflight is not None:
        warning = preflight()
        if warning:
            print(warning + "\n")

    agent = agent_config["builder"]()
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Запуск одного из LangChain-агентов.")
    parser.add_argument(
        "agent",
        nargs="?",
        help="Какого агента запустить: 1/economic, 2/weather, 3/news",
    )
    args = parser.parse_args()

    config = _resolve_agent(args.agent) if args.agent else _prompt_for_agent()
    interactive_mode(config)


if __name__ == "__main__":
    main()
