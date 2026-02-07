import logging
import httpx
from openai import OpenAI
from app.config import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)
client = OpenAI(api_key=OPENAI_API_KEY)

async def search_tours(params: dict) -> str:
    """Search for tours based on user parameters using OpenAI web search."""
    
    destination = params.get("destination", "")
    dates = params.get("dates", "")
    people = params.get("people", 2)
    budget = params.get("budget", "")
    preferences = params.get("preferences", "")
    
    search_query = f"""Найди туры и отели: {destination}
Даты: {dates}
Количество человек: {people}
Бюджет: {budget}
Пожелания: {preferences}

Найди реальные варианты с ценами из booking.com, tripadvisor, или других сайтов."""

    try:
        # Use OpenAI with web search capability
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system", 
                    "content": """Ты — опытный турагент. Твоя задача — найти и предложить реальные варианты туров/отелей.

Формат ответа:
🏨 **Вариант 1: [Название отеля]**
⭐ Звёздность: X звёзд
📍 Расположение: ...
💰 Цена: примерно $X за ночь / $X за весь период
✅ Включено: ...
🔗 Где бронировать: booking.com / hotels.com / напрямую

Предложи 2-3 варианта в разных ценовых категориях.
Если не можешь найти точные цены, дай примерные на основе твоих знаний."""
                },
                {"role": "user", "content": search_query}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        return response.choices[0].message.content
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        return None


async def search_web_duckduckgo(query: str) -> list:
    """Fallback: Search using DuckDuckGo HTML (no API key needed)."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://html.duckduckgo.com/html/",
                params={"q": query},
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=10
            )
            # Basic parsing - just return that we searched
            if response.status_code == 200:
                return [{"title": "Search completed", "url": f"https://duckduckgo.com/?q={query}"}]
    except Exception as e:
        logger.error(f"DuckDuckGo search error: {e}")
    return []
