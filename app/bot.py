import logging
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI
from app.config import TELEGRAM_BOT_TOKEN, OPENAI_API_KEY, OPENAI_MODEL
from app.search import search_tours

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

client = OpenAI(api_key=OPENAI_API_KEY)

# Store conversation history per user
conversations = {}

SYSTEM_PROMPT = """Ты — дружелюбный турагент-бот. Твоя задача — помочь пользователю подобрать идеальный тур.

ВАЖНО: Веди диалог естественно и дружелюбно на русском языке.

Тебе нужно узнать у пользователя:
1. Куда он хочет поехать (страна/город)
2. На какие даты (примерные)
3. Сколько человек едет
4. Какой примерный бюджет
5. Особые пожелания (тип отдыха: пляж/экскурсии/горы, звёздность отеля, питание, и т.д.)

Задавай вопросы по одному, не все сразу! Будь вежлив и помогай с выбором.

Когда у тебя есть достаточно информации для поиска, ответь JSON в формате:
{"ready": true, "destination": "...", "dates": "...", "people": N, "budget": "...", "preferences": "..."}

Если информации недостаточно, просто продолжай диалог обычным текстом.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversations[user_id] = []
    
    welcome = """👋 Привет! Я ваш персональный турагент-бот!

Я помогу подобрать идеальный тур для вас. Расскажите, куда бы вы хотели поехать? 🌍✈️"""
    
    await update.message.reply_text(welcome)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text
    
    if user_id not in conversations:
        conversations[user_id] = []
    
    conversations[user_id].append({"role": "user", "content": user_message})
    
    # Call OpenAI
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversations[user_id]
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        assistant_message = response.choices[0].message.content
        conversations[user_id].append({"role": "assistant", "content": assistant_message})
        
        # Check if ready to search
        if '{"ready": true' in assistant_message or '"ready":true' in assistant_message:
            try:
                # Extract JSON from response
                start_idx = assistant_message.find('{')
                end_idx = assistant_message.rfind('}') + 1
                if start_idx != -1 and end_idx > start_idx:
                    json_str = assistant_message[start_idx:end_idx]
                    search_params = json.loads(json_str)
                    
                    if search_params.get("ready"):
                        await update.message.reply_text("🔍 Отлично! Ищу подходящие варианты для вас...")
                        
                        # Search for tours
                        results = await search_tours(search_params)
                        
                        if results:
                            await update.message.reply_text(results)
                        else:
                            await update.message.reply_text("К сожалению, не удалось найти варианты. Попробуйте изменить параметры поиска.")
                        return
            except json.JSONDecodeError:
                pass
        
        await update.message.reply_text(assistant_message)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text("Извините, произошла ошибка. Попробуйте ещё раз.")

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎤 Голосовые сообщения пока не поддерживаются. Пожалуйста, напишите текстом!")

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    
    logger.info("TourAgent bot started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
