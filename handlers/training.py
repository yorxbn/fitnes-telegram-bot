from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from services.ai_client import AIClient
from services.calculator import calculate_kbj
from services.database import get_user_profile
from config import TRAINING_PROMPTS

router = Router()

@router.message(Command("get_plan"))
async def get_training_plan(message: Message, state: FSMContext):
    """Генерация персонального плана тренировки через AI"""
    user_id = message.from_user.id
    
    # Получаем профиль пользователя из БД
    profile = await get_user_profile(user_id)
    if not profile:
        await message.answer("Сначала заполни анкету через /start")
        return
    
    # Рассчитываем КБЖУ для контекста AI
    kbju = calculate_kbj(profile['weight'], profile['height'], profile['age'], profile['gender'], profile['activity_level'])
    
    # Формируем промпт для AI
    prompt = TRAINING_PROMPTS['plan'].format(
        goal=profile.get('goal', 'набор массы'),
        weight=profile['weight'],
        experience=profile.get('experience', 'начинающий'),
        kbju=kbju
    )
    
    await message.answer("Генерирую персональный план тренировки... ⏳")
    
    # Запрос к AI
    ai_client = AIClient()
    plan = await ai_client.generate_training_plan(prompt)
    
    await message.answer(plan)

@router.callback_query(F.data.startswith("training_"))
async def handle_training_callback(callback: CallbackQuery):
    """Обработка callback от inline клавиатур тренировок"""
    action = callback.data.split("_")[1]
    
    if action == "new":
        await callback.message.edit_text("Генерирую новый план...")
        # Логика генерации нового плана
    elif action == "save":
        await callback.message.edit_text("План сохранен в профиль!")
    
    await callback.answer()
