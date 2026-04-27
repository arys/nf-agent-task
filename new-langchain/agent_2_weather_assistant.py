"""
Агент 2: Погодный Помощник (LangChain 1.x)
Использует OpenWeatherMap API.
"""

import os
import requests

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from dotenv import load_dotenv

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "demo")
BASE_URL = "https://api.openweathermap.org/data/2.5"


# ====== HELPERS ======

def kelvin_to_celsius(kelvin: float) -> float:
    return kelvin - 273.15


def kelvin_to_fahrenheit(kelvin: float) -> float:
    return (kelvin - 273.15) * 9 / 5 + 32


# ====== TOOLS ======

@tool
def get_current_weather(city: str) -> str:
    """
    Получить текущую погоду в городе.

    Args:
        city: Название города (например, 'Almaty', 'Moscow', 'New York').

    Returns:
        Строка с информацией о текущей погоде.
    """
    try:
        url = f"{BASE_URL}/weather"
        params = {
            'q': city,
            'appid': OPENWEATHER_API_KEY,
            'lang': 'ru'
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        temp_k = data['main']['temp']
        feels_like_k = data['main']['feels_like']
        humidity = data['main']['humidity']
        pressure = data['main']['pressure']
        wind_speed = data['wind']['speed']
        description = data['weather'][0]['description']

        temp_c = kelvin_to_celsius(temp_k)
        feels_like_c = kelvin_to_celsius(feels_like_k)

        result = f"Текущая погода в {city}:\n"
        result += f"- Температура: {temp_c:.1f}°C (ощущается как {feels_like_c:.1f}°C)\n"
        result += f"- Описание: {description}\n"
        result += f"- Влажность: {humidity}%\n"
        result += f"- Давление: {pressure} гПа\n"
        result += f"- Ветер: {wind_speed} м/с"

        return result

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return f"Город '{city}' не найден"
        elif e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный OPENWEATHER_API_KEY"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при получении погоды: {str(e)}"


@tool
def get_forecast(city: str, days: int = 3) -> str:
    """
    Получить прогноз погоды на несколько дней.

    Args:
        city: Название города.
        days: Количество дней (макс. 5).

    Returns:
        Строка с прогнозом погоды.
    """
    try:
        url = f"{BASE_URL}/forecast"
        params = {
            'q': city,
            'appid': OPENWEATHER_API_KEY,
            'lang': 'ru',
            'cnt': days * 8
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        result = f"Прогноз погоды для {city} на {days} дней:\n\n"

        for item in data['list'][:days * 8:8]:
            date = item['dt_txt'].split(' ')[0]
            temp_k = item['main']['temp']
            temp_c = kelvin_to_celsius(temp_k)
            description = item['weather'][0]['description']
            humidity = item['main']['humidity']

            result += f"{date}:\n"
            result += f"  - Температура: {temp_c:.1f}°C\n"
            result += f"  - Описание: {description}\n"
            result += f"  - Влажность: {humidity}%\n\n"

        return result.strip()

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return f"Город '{city}' не найден"
        elif e.response.status_code == 401:
            return "Ошибка API ключа. Установите корректный OPENWEATHER_API_KEY"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при получении прогноза: {str(e)}"


@tool
def convert_temperature(value: float, from_unit: str, to_unit: str) -> str:
    """
    Конвертировать температуру между единицами измерения (C, F, K).

    Args:
        value: Значение температуры.
        from_unit: Исходная единица ('C', 'F', 'K').
        to_unit: Целевая единица ('C', 'F', 'K').

    Returns:
        Строка с результатом конвертации.
    """
    try:
        from_unit = from_unit.upper()
        to_unit = to_unit.upper()

        if from_unit == 'C':
            kelvin = value + 273.15
        elif from_unit == 'F':
            kelvin = (value - 32) * 5 / 9 + 273.15
        elif from_unit == 'K':
            kelvin = value
        else:
            return f"Неизвестная единица: {from_unit}. Используйте: C, F, K"

        if to_unit == 'C':
            result = kelvin_to_celsius(kelvin)
        elif to_unit == 'F':
            result = kelvin_to_fahrenheit(kelvin)
        elif to_unit == 'K':
            result = kelvin
        else:
            return f"Неизвестная единица: {to_unit}. Используйте: C, F, K"

        return f"{value}°{from_unit} = {result:.2f}°{to_unit}"

    except Exception as e:
        return f"Ошибка при конвертации температуры: {str(e)}"


@tool
def recommend_clothing(temperature: float, condition: str = "ясно") -> str:
    """
    Порекомендовать одежду на основе температуры и погодных условий.

    Args:
        temperature: Температура в градусах Цельсия.
        condition: Погодные условия (ясно, дождь, снег и т.д.).

    Returns:
        Строка с рекомендациями по одежде.
    """
    try:
        clothing = []
        condition = condition.lower()

        if temperature < -15:
            clothing += ["Тёплая зимняя куртка/пуховик", "Термобельё", "Шерстяной свитер",
                         "Шапка, шарф, перчатки", "Тёплая обувь"]
        elif -15 <= temperature < 0:
            clothing += ["Зимняя куртка", "Тёплый свитер", "Шапка и перчатки", "Зимняя обувь"]
        elif 0 <= temperature < 10:
            clothing += ["Демисезонная куртка", "Кофта или свитер", "Джинсы", "Шапка (опционально)"]
        elif 10 <= temperature < 20:
            clothing += ["Лёгкая куртка или ветровка", "Рубашка или блузка", "Джинсы или брюки"]
        elif 20 <= temperature < 30:
            clothing += ["Футболка или рубашка с коротким рукавом", "Шорты или лёгкие брюки", "Лёгкая обувь"]
        else:
            clothing += ["Лёгкая дышащая одежда", "Шорты и футболка",
                         "Солнцезащитные очки", "Головной убор от солнца"]

        if 'дождь' in condition or 'ливень' in condition:
            clothing.append("Зонт или дождевик")
        if 'снег' in condition:
            clothing.append("Водонепроницаемая обувь")
        if 'ветер' in condition:
            clothing.append("Ветрозащитная одежда")

        result = f"Рекомендации по одежде для {temperature}°C ({condition}):\n\n"
        for idx, item in enumerate(clothing, 1):
            result += f"{idx}. {item}\n"

        return result.strip()

    except Exception as e:
        return f"Ошибка при формировании рекомендаций: {str(e)}"


@tool
def compare_cities_weather(city1: str, city2: str) -> str:
    """
    Сравнить погоду в двух городах.

    Args:
        city1: Первый город.
        city2: Второй город.

    Returns:
        Строка со сравнением погоды.
    """
    try:
        url = f"{BASE_URL}/weather"

        params1 = {'q': city1, 'appid': OPENWEATHER_API_KEY, 'lang': 'ru'}
        params2 = {'q': city2, 'appid': OPENWEATHER_API_KEY, 'lang': 'ru'}

        response1 = requests.get(url, params=params1, timeout=10)
        response2 = requests.get(url, params=params2, timeout=10)

        response1.raise_for_status()
        response2.raise_for_status()

        data1 = response1.json()
        data2 = response2.json()

        temp1 = kelvin_to_celsius(data1['main']['temp'])
        temp2 = kelvin_to_celsius(data2['main']['temp'])
        desc1 = data1['weather'][0]['description']
        desc2 = data2['weather'][0]['description']

        result = "Сравнение погоды:\n\n"
        result += f"{city1}:\n  - Температура: {temp1:.1f}°C\n  - Описание: {desc1}\n\n"
        result += f"{city2}:\n  - Температура: {temp2:.1f}°C\n  - Описание: {desc2}\n\n"

        temp_diff = abs(temp1 - temp2)
        result += f"Разница температур: {temp_diff:.1f}°C\n"

        if temp1 > temp2:
            result += f"В {city1} теплее, чем в {city2}"
        elif temp2 > temp1:
            result += f"В {city2} теплее, чем в {city1}"
        else:
            result += "Температура одинаковая"

        return result

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return "Один из городов не найден"
        elif e.response.status_code == 401:
            return "Ошибка API ключа"
        else:
            return f"Ошибка HTTP: {e.response.status_code}"
    except Exception as e:
        return f"Ошибка при сравнении городов: {str(e)}"


# ====== СОЗДАНИЕ АГЕНТА ======

SYSTEM_PROMPT = """Ты - дружелюбный погодный помощник и консультант.

Твои возможности:
- Получать актуальную информацию о погоде в любом городе мира
- Предоставлять прогноз погоды на несколько дней
- Конвертировать температуру между разными единицами измерения
- Давать рекомендации по одежде на основе погодных условий
- Сравнивать погоду в разных городах

Твой стиль:
- Дружелюбный и полезный
- Краткие, но информативные ответы
- Всегда указывай единицы измерения
- Запоминай город пользователя для удобства

Примеры городов:
- Almaty, Astana (Казахстан)
- Moscow (Россия)
- New York, Los Angeles (США)
- London (Великобритания)
- Paris (Франция)

Используй доступные инструменты для получения актуальных данных о погоде."""


def create_weather_agent():
    """Создать погодного агента (LangChain 1.x / LangGraph)."""

    model = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    tools = [
        get_current_weather,
        get_forecast,
        convert_temperature,
        recommend_clothing,
        compare_cities_weather,
    ]

    checkpointer = InMemorySaver()

    return create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
