# TourAgent Bot 🌍✈️

AI-powered Telegram bot that helps users find and book tours.

## Features

- 🤖 Conversational AI powered by OpenAI GPT-4o
- 🔍 Searches for tours, hotels, and travel packages
- 🇷🇺 Russian language support
- 📱 Easy-to-use Telegram interface

## Setup

1. Create a Telegram bot via [@BotFather](https://t.me/BotFather)
2. Get your OpenAI API key from [OpenAI](https://platform.openai.com)
3. Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run the bot:

```bash
python run.py
```

## Docker Deployment

```bash
docker-compose up -d
```

## Usage

1. Start the bot with `/start`
2. Tell the bot where you want to travel
3. Answer questions about dates, budget, preferences
4. Get personalized tour recommendations!

## Environment Variables

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token |
| `OPENAI_API_KEY` | Your OpenAI API key |
| `OPENAI_MODEL` | OpenAI model to use (default: gpt-4o) |

## License

MIT
