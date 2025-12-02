from aiogram import Router, types
from aiogram.filters import Command
from services.database import db_manager
import logging
import pandas as pd

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("nutrition"))
async def nutrition_command(message: types.Message):
    help_text = (
        "**Управление питанием и трекингом**\n\n"
        "**Трекинг питания:**\n"
        "/track 120 50 200 1800\n\n"
        "**Трекинг веса:**\n"
        "/weight 85.5\n\n"
        "**Просмотр данных:**\n"
        "/today - сегодняшние показатели\n"
        "/stats - статистика за неделю\n\n"
        "**Рекомендации:**\n"
        "/calories - расчет суточной нормы КБЖУ"
    )
    await message.answer(help_text)


@router.message(Command("track"))
async def track_nutrition(message: types.Message):
    try:
        args = message.text.split()[1:]
        
        if len(args) != 4:
            await message.answer(
                "Используй: /track <белки> <жиры> <углеводы> <калории>\n"
                "Пример: /track 120 50 200 1800"
            )
            return
        
        protein = float(args[0])
        fat = float(args[1])
        carbs = float(args[2])
        calories = int(args[3])
        user_id = message.from_user.id
        
        success = await db_manager.add_metric(
            user_id=user_id,
            protein=protein,
            fat=fat,
            carbs=carbs,
            calories=calories
        )
        
        if success:
            response_text = (
                f"**Данные сохранены!**\n\n"
                f"Белки: {protein}г\n"
                f"Жиры: {fat}г\n"
                f"Углеводы: {carbs}г\n"
                f"Калории: {calories} ккал"
            )
            await message.answer(response_text)
        else:
            await message.answer("Ошибка при сохранении данных")
            
    except ValueError:
        await message.answer("Вводи числа через пробел!")
    except Exception as e:
        logger.error(f"Error in track_nutrition: {e}")
        await message.answer("Ошибка при сохранении")


@router.message(Command("weight"))
async def track_weight(message: types.Message):
    try:
        args = message.text.split()[1:]
        
        if not args:
            await message.answer("Укажи вес: /weight 85.5")
            return
        
        weight = float(args[0])
        user_id = message.from_user.id
        
        if weight < 30 or weight > 300:
            await message.answer("Укажи реальный вес (30-300 кг)")
            return
        
        success = await db_manager.add_metric(user_id=user_id, weight=weight)
        
        if success:
            await message.answer(f"Вес {weight}кг сохранен!")
        else:
            await message.answer("Ошибка сохранения веса")
            
    except ValueError:
        await message.answer("Введи число: /weight 85.5")
    except Exception as e:
        logger.error(f"Error in track_weight: {e}")
        await message.answer("Ошибка при сохранении веса")


@router.message(Command("today"))
async def show_today_metrics(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=1)
        
        if metrics.empty:
            await message.answer("Сегодня еще нет записей")
            return
        
        today_data = metrics.iloc[0]
        response = "**Сегодняшние показатели:**\n\n"
        
        if pd.notna(today_data['weight']):
            response += f"Вес: {today_data['weight']} кг\n"
        
        if pd.notna(today_data['calories']):
            response += f"Питание:\n"
            response += f"   Белки: {today_data['protein']}г\n"
            response += f"   Жиры: {today_data['fat']}г\n"
            response += f"   Углеводы: {today_data['carbs']}г\n"
            response += f"   Калории: {today_data['calories']} ккал"
        
        await message.answer(response)
    except Exception as e:
        logger.error(f"Error in show_today_metrics: {e}")
        await message.answer("Ошибка при получении данных")


@router.message(Command("calories"))
async def calculate_calories(message: types.Message):
    await message.answer(
        "**Расчет КБЖУ**\n\n"
        "Сначала заполни анкету через /start"
    )


@router.message(Command("weekly_stats"))
async def show_weekly_stats(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=7)
        
        if metrics.empty:
            await message.answer("За неделю нет данных для статистики")
            return
        
        avg_calories = metrics['calories'].mean()
        avg_weight = metrics['weight'].mean()
        response = f"**Статистика за неделю:**\n\nЗаписей: {len(metrics)}\n"
        
        if pd.notna(avg_calories):
            response += f"Средние калории: {avg_calories:.0f} ккал/день\n"
        
        if pd.notna(avg_weight):
            response += f"Средний вес: {avg_weight:.1f} кг"
        
        await message.answer(response)
    except Exception as e:
        logger.error(f"Error in show_weekly_stats: {e}")
        await message.answer("Ошибка при расчете статистики")