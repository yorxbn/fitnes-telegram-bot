# fitness_bot_fixed.py
import asyncio
import logging
import sqlite3
import pandas as pd
import os
from datetime import date
from typing import Optional, Dict, Any

from aiogram import Bot, Dispatcher, Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import aiohttp
import json

# ============ КОНФИГУРАЦИЯ ============
BOT_TOKEN = "7501922827:AAGpipik4HyFtjXz-59WnIS2WAl5opAxfV4"  # токен
AI_API_KEY = os.getenv("AI_API_KEY", "")
AI_API_URL = "https://api.openai.com/v1/chat/completions"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============ БАЗА ДАННЫХ ============
class SimpleDB:
    def __init__(self):
        self.db_path = "fitness_simple.db"
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                age INTEGER,
                weight REAL,
                height REAL,
                gender TEXT,
                activity_level TEXT,
                experience TEXT,
                goal TEXT
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date DATE,
                weight REAL,
                calories INTEGER,
                protein INTEGER,
                fat INTEGER,
                carbs INTEGER
            )
        ''')
        conn.commit()
        conn.close()

    def _get_conn(self):
        return sqlite3.connect(self.db_path)

    async def add_user(self, user_id: int, **kwargs):
        conn = self._get_conn()
        cursor = conn.cursor()

        # Удаляем существующего пользователя
        cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))

        # Вставляем нового
        fields = ['user_id']
        values = [user_id]
        for key, value in kwargs.items():
            if value is not None:
                fields.append(key)
                values.append(value)

        placeholders = ', '.join(['?' for _ in values])
        field_names = ', '.join(fields)

        cursor.execute(f'INSERT INTO users ({field_names}) VALUES ({placeholders})', values)
        conn.commit()
        conn.close()
        return True

    async def get_user(self, user_id: int):
        conn = self._get_conn()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    async def add_metric(self, user_id: int, **kwargs):
        conn = self._get_conn()
        cursor = conn.cursor()

        today = date.today().isoformat()
        fields = ['user_id', 'date']
        values = [user_id, today]

        for key, value in kwargs.items():
            if value is not None:
                fields.append(key)
                values.append(value)

        placeholders = ', '.join(['?' for _ in values])
        field_names = ', '.join(fields)

        cursor.execute(f'INSERT INTO user_metrics ({field_names}) VALUES ({placeholders})', values)
        conn.commit()
        conn.close()
        return True


db = SimpleDB()


# ============ AI КЛИЕНТ ============
class SimpleAI:
    async def generate_training_plan(self, prompt: str):
        if not AI_API_KEY:
            return "БАЗОВЫЙ ПЛАН ТРЕНИРОВОК\n\nТренируйтесь 3 раза в неделю:\n• Пн: Грудь+Спина\n• Ср: Ноги\n• Пт: Руки+Плечи\n\nНачинайте с легких весов!"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                        AI_API_URL,
                        headers={"Authorization": f"Bearer {AI_API_KEY}", "Content-Type": "application/json"},
                        json={
                            "model": "gpt-3.5-turbo",
                            "messages": [{"role": "user", "content": prompt}],
                            "max_tokens": 1000
                        },
                        timeout=30
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
                    else:
                        return "АЛЬТЕРНАТИВНЫЙ ПЛАН\n\nЗанимайтесь 4 раза в неделю:\n1. Ноги\n2. Грудь+Трицепс\n3. Спина+Бицепс\n4. Плечи+Пресс"
        except:
            return "ПРОСТОЙ ПЛАН\n\nТренировки 3 раза в неделю:\n• Базовые упражнения\n• 3 подхода по 8-12 повторений\n• Отдых 60-90 секунд"


ai_client = SimpleAI()

# ============ РОУТЕР И СОСТОЯНИЯ ============
router = Router()


class TrainingStates(StatesGroup):
    location = State()
    days = State()


# ============ ОБРАБОТЧИКИ ============
@router.message(Command("start"))
async def cmd_start(message: types.Message):
    keyboard = [[types.KeyboardButton(text="Тренировки"), types.KeyboardButton(text="Питание")]]
    await message.answer(
        "Добро пожаловать в Фитнес-Бот!\n\n"
        "Используйте /get_plan для плана тренировок\n"
        "Или /track для записи питания",
        reply_markup=types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    )


@router.message(Command("get_plan"))
async def get_plan(message: types.Message, state: FSMContext):
    user = await db.get_user(message.from_user.id)
    if not user:
        await message.answer("Сначала заполните профиль командой /profile")
        return

    keyboard = [[types.KeyboardButton(text="Дома")], [types.KeyboardButton(text="Зал")]]
    await message.answer("Где будете тренироваться?",
                         reply_markup=types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True))
    await state.set_state(TrainingStates.location)


@router.message(TrainingStates.location)
async def process_location(message: types.Message, state: FSMContext):
    await state.update_data(location=message.text)
    await message.answer("Какие дни? (например: Пн, Ср, Пт)", reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(TrainingStates.days)


@router.message(TrainingStates.days)
async def process_days(message: types.Message, state: FSMContext):
    user_data = await state.get_data()
    user = await db.get_user(message.from_user.id)

    prompt = f"Создай план тренировок для: цель={user.get('goal')}, вес={user.get('weight')}кг, место={user_data['location']}, дни={message.text}"
    plan = await ai_client.generate_training_plan(prompt)

    await message.answer(f"Ваш план тренировок:\n\n{plan[:2000]}")
    await state.clear()


@router.message(Command("track"))
async def track_nutrition(message: types.Message):
    try:
        args = message.text.split()[1:]
        if len(args) == 4:
            protein, fat, carbs, calories = map(float, args[:3] + [args[3]])
            await db.add_metric(
                user_id=message.from_user.id,
                protein=protein,
                fat=fat,
                carbs=carbs,
                calories=calories
            )
            await message.answer(f"Сохранено: Белки {protein}г, Жиры {fat}г, Углеводы {carbs}г, Калории {calories}ккал")
        elif len(args) == 1:
            weight = float(args[0])
            await db.add_metric(user_id=message.from_user.id, weight=weight)
            await message.answer(f"Вес {weight}кг сохранен")
        else:
            await message.answer(
                "Форматы:\n• /track 120 50 200 1800 (белки жиры углеводы калории)\n• /track 85.5 (вес)")
    except:
        await message.answer("Используйте числа!")


@router.message(Command("profile"))
async def set_profile(message: types.Message):
    await message.answer(
        "Заполните профиль. Отправьте данные в формате:\n\n"
        "возраст вес рост цель\n\n"
        "Пример:\n"
        "25 70.5 175 похудение\n\n"
        "Доступные цели: похудение, поддержание, набор_массы"
    )


@router.message(lambda message: message.text == "Тренировки")
async def training_button(message: types.Message):
    await message.answer("Используйте /get_plan для получения плана тренировок")


@router.message(lambda message: message.text == "Питание")
async def nutrition_button(message: types.Message):
    await message.answer("Используйте /track для записи питания и веса")


@router.message()
async def handle_all(message: types.Message):
    await message.answer(
        "Используйте команды:\n"
        "• /get_plan - план тренировок\n"
        "• /track - запись питания\n"
        "• /profile - настройка профиля"
    )


# ============ ЗАПУСК ============
async def main():
    bot = Bot(token=BOT_TOKEN)  # БЕЗ HTML парсинга
    dp = Dispatcher()
    dp.include_router(router)

    print("🤖 Бот запущен!")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())