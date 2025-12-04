import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
AI_API_KEY = os.getenv("AI_API_KEY")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env файле")

AI_API_URL = "https://api.openai.com/v1/chat/completions"
AI_MODEL = "gpt-4o-mini"

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./fitness_bot.db")

REPORTS_DIR = "data/reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

TRAINING_PROMPTS = {
    'plan': """
    Создай план тренировки на 4 дня в неделю для {goal}.
    Параметры: вес {weight}кг, уровень {experience}.
    КБЖУ: {kbju}
    
    Формат:
    📅 День 1: Ноги
    • Приседания 4x8-10
    • ...
    
    Учитывай технику и прогрессию нагрузок.
    """
}