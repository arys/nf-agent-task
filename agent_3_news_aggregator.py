"""
Агент 3: Новостной Агрегатор
Использует NewsAPI для получения актуальных новостей
"""

import os
import requests
from typing import Optional, List
from datetime import datetime, timedelta
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import tool
from langchain.memory import ConversationSummaryBufferMemory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from dotenv import load_dotenv

# Загрузка переменных окружения из .env файла
load_dotenv()

# Настройка API ключей
# os.environ["OPENAI_API_KEY"] = "your-openai-key-here"
# os.environ["NEWS_API_KEY"] = "your-newsapi-key-here"

NEWS_API_KEY = os.getenv("NEWS_API_KEY", "demo")  # demo key для тестирования
BASE_URL = "https://newsapi.org/v2"


# ====== HELPERS ======

def format_article(article: dict) -> str:
    """Форматировать статью для вывода"""
    title = article.get('title', 'Без заголовка')
    description = article.get('description', 'Нет описания')
    source = article.get('source', {}).get('name', 'Неизвестный источник')
    published_at = article.get('publishedAt', '')

    # Форматируем дату
    if published_at:
        try:
            dt = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
            date_str = dt.strftime('%d.%m.%Y %H:%M')
        except:
            date_str = published_at
    else:
        date_str = 'Дата неизвестна'

    result = f"📰 {title}\n"
    result += f"   Источник: {source} | {date_str}\n"
    result += f"   {description}\n"

    url = article.get('url')
    if url:
        result += f"   Ссылка: {url}\n"

    return result


# ====== TOOLS (Инструменты) ======

@tool
def search_news(query: str, language: str = "en", max_results: int = 5) -> str:
    """
    Поиск новостей по ключевому слову.

    Args:
        query: Поисковый запрос (например, 'AI', 'bitcoin', 'Казахстан')
        language: Язык новостей ('en', 'ru', 'es' и т.д.)
        max_results: Максимальное количество результатов (до 10)

    Returns:
        Строка с найденными новостями
    """
    try:
        url = f"{BASE_URL}/everything"
        params = {
            'apiKey': NEWS_API_KEY,
            'q': query,
            'language': language,
            'sortBy': 'publishedAt',
            'pageSize': min(max_results, 10)
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != 'ok':
            return f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}"

        articles = data.get('articles', [])

        if not articles:
            return f"Новостей по запросу '{query}' не найдено"

        result = f"Найдено новостей по запросу '{query}': {data['totalResults']}\n"
        result += f"Показано: {len(articles)}\n\n"

        for idx, article in enumerate(articles, 1):
            result += f"{idx}. " + format_article(article) + "\n"

        return result.strip()

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный NEWS_API_KEY"
        elif e.response.status_code == 429:
            return "Превышен лимит запросов к API"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при поиске новостей: {str(e)}"


@tool
def get_top_headlines(category: Optional[str] = None, country: str = "us", max_results: int = 5) -> str:
    """
    Получить топ новости по категории и стране.

    Args:
        category: Категория новостей ('business', 'entertainment', 'general', 'health', 'science', 'sports', 'technology')
        country: Код страны ('us', 'ru', 'gb', 'fr' и т.д.)
        max_results: Максимальное количество результатов (до 10)

    Returns:
        Строка с топ новостями
    """
    try:
        url = f"{BASE_URL}/top-headlines"
        params = {
            'apiKey': NEWS_API_KEY,
            'country': country,
            'pageSize': min(max_results, 10)
        }

        if category:
            params['category'] = category

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != 'ok':
            return f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}"

        articles = data.get('articles', [])

        if not articles:
            return "Топ новостей не найдено"

        category_str = f" в категории '{category}'" if category else ""
        country_names = {
            'us': 'США',
            'ru': 'России',
            'gb': 'Великобритании',
            'fr': 'Франции',
            'de': 'Германии'
        }
        country_name = country_names.get(country, country.upper())

        result = f"Топ новости в {country_name}{category_str}:\n"
        result += f"Всего: {data['totalResults']}, показано: {len(articles)}\n\n"

        for idx, article in enumerate(articles, 1):
            result += f"{idx}. " + format_article(article) + "\n"

        return result.strip()

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный NEWS_API_KEY"
        elif e.response.status_code == 429:
            return "Превышен лимит запросов к API"
        elif e.response.status_code == 400:
            return f"Неверные параметры запроса. Проверьте категорию и код страны"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при получении топ новостей: {str(e)}"


@tool
def get_sources(category: Optional[str] = None, language: str = "en", country: Optional[str] = None) -> str:
    """
    Получить список источников новостей.

    Args:
        category: Категория источников ('business', 'entertainment', 'general', 'health', 'science', 'sports', 'technology')
        language: Язык источников ('en', 'ru', 'es' и т.д.)
        country: Код страны ('us', 'ru', 'gb' и т.д.)

    Returns:
        Строка со списком источников
    """
    try:
        url = f"{BASE_URL}/top-headlines/sources"
        params = {
            'apiKey': NEWS_API_KEY,
            'language': language
        }

        if category:
            params['category'] = category
        if country:
            params['country'] = country

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != 'ok':
            return f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}"

        sources = data.get('sources', [])

        if not sources:
            return "Источники не найдены"

        result = f"Найдено источников: {len(sources)}\n\n"

        for idx, source in enumerate(sources, 1):
            name = source.get('name', 'Без названия')
            description = source.get('description', 'Нет описания')
            url_source = source.get('url', '')
            category_src = source.get('category', 'general')

            result += f"{idx}. {name} ({category_src})\n"
            result += f"   {description}\n"
            if url_source:
                result += f"   {url_source}\n"
            result += "\n"

        return result.strip()

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный NEWS_API_KEY"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при получении источников: {str(e)}"


@tool
def search_news_by_date(query: str, days_ago: int = 7, language: str = "en") -> str:
    """
    Поиск новостей за определённый период.

    Args:
        query: Поисковый запрос
        days_ago: Сколько дней назад искать (до 30)
        language: Язык новостей

    Returns:
        Строка с новостями за период
    """
    try:
        # Вычисляем даты
        to_date = datetime.now()
        from_date = to_date - timedelta(days=min(days_ago, 30))

        url = f"{BASE_URL}/everything"
        params = {
            'apiKey': NEWS_API_KEY,
            'q': query,
            'language': language,
            'from': from_date.strftime('%Y-%m-%d'),
            'to': to_date.strftime('%Y-%m-%d'),
            'sortBy': 'publishedAt',
            'pageSize': 5
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != 'ok':
            return f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}"

        articles = data.get('articles', [])

        if not articles:
            return f"Новостей по запросу '{query}' за последние {days_ago} дней не найдено"

        result = f"Новости по запросу '{query}' за последние {days_ago} дней:\n"
        result += f"Найдено: {data['totalResults']}, показано: {len(articles)}\n\n"

        for idx, article in enumerate(articles, 1):
            result += f"{idx}. " + format_article(article) + "\n"

        return result.strip()

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный NEWS_API_KEY"
        elif e.response.status_code == 429:
            return "Превышен лимит запросов к API"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при поиске новостей по дате: {str(e)}"


@tool
def summarize_news_topic(topic: str, max_articles: int = 3) -> str:
    """
    Получить краткую сводку новостей по теме.

    Args:
        topic: Тема для поиска
        max_articles: Количество статей для анализа

    Returns:
        Строка с кратким обзором темы
    """
    try:
        url = f"{BASE_URL}/everything"
        params = {
            'apiKey': NEWS_API_KEY,
            'q': topic,
            'sortBy': 'publishedAt',
            'pageSize': max_articles,
            'language': 'en'
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if data['status'] != 'ok':
            return f"Ошибка API: {data.get('message', 'Неизвестная ошибка')}"

        articles = data.get('articles', [])

        if not articles:
            return f"Новостей по теме '{topic}' не найдено"

        result = f"Краткий обзор новостей по теме '{topic}':\n\n"

        for idx, article in enumerate(articles, 1):
            title = article.get('title', 'Без заголовка')
            description = article.get('description', '')
            source = article.get('source', {}).get('name', 'Неизвестный источник')

            result += f"{idx}. {title}\n"
            result += f"   [{source}] {description}\n\n"

        result += f"\nВсего найдено статей: {data['totalResults']}"

        return result.strip()

    except Exception as e:
        return f"Ошибка при создании обзора: {str(e)}"


# ====== СОЗДАНИЕ АГЕНТА ======

def create_news_agent():
    """Создать новостного агента"""

    # Инициализация LLM
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    # Список инструментов
    tools = [
        search_news,
        get_top_headlines,
        get_sources,
        search_news_by_date,
        summarize_news_topic
    ]

    # Создание памяти
    memory = ConversationSummaryBufferMemory(
        llm=llm,
        memory_key="chat_history",
        return_messages=True,
        max_token_limit=200
    )

    # Системный промпт
    system_prompt = """Ты - умный новостной агрегатор и аналитик.

Твои возможности:
- Поиск актуальных новостей по любой теме
- Получение топ новостей по категориям и странам
- Поиск новостей за определённый период
- Составление кратких обзоров по темам
- Поиск надёжных источников новостей

Категории новостей:
- business (бизнес)
- entertainment (развлечения)
- general (общие)
- health (здоровье)
- science (наука)
- sports (спорт)
- technology (технологии)

Коды стран:
- us (США)
- ru (Россия)
- gb (Великобритания)
- fr (Франция)
- de (Германия)

Языки:
- en (английский)
- ru (русский)
- es (испанский)
- fr (французский)

Твой стиль:
- Объективный и непредвзятый
- Краткий, но информативный
- Указывай источники новостей
- Запоминай интересы пользователя для персонализации

Используй доступные инструменты для получения актуальной информации."""

    # Создание промпта
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])

    # Создание агента
    agent = create_openai_tools_agent(llm, tools, prompt)

    # Создание executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        handle_parsing_errors=True
    )

    return agent_executor


