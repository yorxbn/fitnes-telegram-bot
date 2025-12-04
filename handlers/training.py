from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from services.ai_client import AIClient
from services.calculator import calculate_kbj
from services.database import db_manager
from config import TRAINING_PROMPTS

router = Router()

@router.message(Command("get_plan"))
async def get_training_plan(message: Message):
    user_id = message.from_user.id
    
    user_data = await db_manager.get_user(user_id)
    if not user_data:
        await message.answer("Сначала заполни анкету через /start")
        return
    
    goal = user_data.get('goal', 'поддержание')
    weight = user_data.get('weight', 70.0)
    height = user_data.get('height', 175.0)
    age = user_data.get('age', 25)
    gender = user_data.get('gender', 'мужчина')
    activity_level = user_data.get('activity_level', 'средняя')
    experience = user_data.get('experience', 'начинающий')
    
    kbju = calculate_kbj(
        weight=weight,
        height=height,
        age=age,
        gender=gender,
        activity_level=activity_level,
        goal=goal
    )
    
    kbju_text = f"Калории: {kbju['calories']} ккал, Белки: {kbju['protein']}г, Жиры: {kbju['fat']}г, Углеводы: {kbju['carbs']}г"
    
    prompt = TRAINING_PROMPTS['plan'].format(
        goal=goal,
        weight=weight,
        experience=experience,
        kbju=kbju_text
    )
    
    wait_msg = await message.answer("Генерирую персональный план тренировки... ⏳")
    
    ai_client = AIClient()
    plan = await ai_client.generate_training_plan(prompt)
    
    await wait_msg.delete()
    
    if len(plan) > 4000:
        parts = [plan[i:i+4000] for i in range(0, len(plan), 4000)]
        for part in parts:
            await message.answer(part)
    else:
        await message.answer(plan)

@router.callback_query(F.data.startswith("training_"))
async def handle_training_callback(callback: CallbackQuery):
    action = callback.data.split("_")[1]
    
    if action == "new":
        await callback.message.edit_text("Генерирую новый план...")
    elif action == "save":
        await callback.message.edit_text("План сохранен в профиль!")
    
    await callback.answer()