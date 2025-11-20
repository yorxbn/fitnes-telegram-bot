import sys
import os
from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from services.database import DatabaseManager
import logging
import pandas as pd

logger = logging.getLogger(__name__)
db = DatabaseManager() #эксземпляр базы данных

async def nutrition_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
**Управление питанием и трекингом**

**Трекинг питания:**
/track 120 50 200 1800

**Трекинг веса:**
/weight 85.5

**Просмотр данных:**
/today - сегодняшние показатели
/stats - статистика за неделю

**Рекомендации:**
/calories - расчет суточной нормы КБЖУ
    """
    await update.message.reply_text(help_text)

async def track_nutrition(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not context.args or len(context.args) != 4:
            await update.message.reply_text(
                "Используй: /track <белки> <жиры> <углеводы> <калории>\n"
                "Пример: /track 120 50 200 1800"
            )
            return
        #парсирование
        protein = float(context.args[0])
        fat = float(context.args[1])
        carbs = float(context.args[2])
        calories = int(context.args[3])
        user_id = update.effective_user.id
        #сохранение в базу данных
        success = db.add_metric(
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
            #исключения
            await update.message.reply_text(response_text)
        else:
            await update.message.reply_text("Ошибка при сохранении данных")
            
    except ValueError:
        await update.message.reply_text("Вводи числа через пробел!")
    except Exception as e:
        logger.error(f"Error in track_nutrition: {e}")
        await update.message.reply_text("Ошибка при сохранении")
#вес пользователя
async def track_weight(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if not context.args:
            await update.message.reply_text("Укажи вес: /weight 85.5")
            return
        
        weight = float(context.args[0])
        user_id = update.effective_user.id
        
        if weight < 30 or weight > 300: #исключения
            await update.message.reply_text("Укажи реальный вес (30-300 кг)") #вывод ошибки пользователю
            return
        
        success = db.add_metric(user_id=user_id, weight=weight) #сохранение веса в базу данных
        
        if success:
            await update.message.reply_text(f"Вес {weight}кг сохранен!")
        else:
            await update.message.reply_text("Ошибка сохранения веса")
            
    except ValueError:
        await update.message.reply_text("Введи число: /weight 85.5")
    except Exception as e:
        logger.error(f"Error in track_weight: {e}")
        await update.message.reply_text("Ошибка при сохранении веса")

async def show_today_metrics(update: Update, context: ContextTypes.DEFAULT_TYPE): #записи
    try:
        user_id = update.effective_user.id
        metrics = db.get_user_metrics(user_id, days=1)
        
        if metrics.empty:
            await update.message.reply_text("Сегодня еще нет записей")
            return
        
        today_data = metrics.iloc[0]
        response = "**Сегодняшние показатели:**\n\n"
        
        if pd.notna(today_data['weight']): #ежедневный трекинг веса
            response += f"Вес: {today_data['weight']} кг\n" 
            #вывод пользователю
        
        if pd.notna(today_data['calories']):
            response += f"Питание:\n"
            response += f"   Белки: {today_data['protein']}г\n"
            response += f"   Жиры: {today_data['fat']}г\n"
            response += f"   Углеводы: {today_data['carbs']}г\n"
            response += f"   Калории: {today_data['calories']} ккал"
        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f"Error in show_today_metrics: {e}")
        await update.message.reply_text("Ошибка при получении данных")

async def calculate_calories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "**Расчет КБЖУ**\n\n"
        "Сначала заполни анкету через /start"
    )
#аналитика/статистика за неделю
async def show_weekly_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        metrics = db.get_user_metrics(user_id, days=7)
        if metrics.empty:
            await update.message.reply_text("За неделю нет данных для статистики")
            return
        #если не ошибка то вывести рез
        avg_calories = metrics['calories'].mean()
        avg_weight = metrics['weight'].mean()
        response = f"**Статистика за неделю:**\n\nЗаписей: {len(metrics)}\n"
        #вывод значений
        if pd.notna(avg_calories):
            response += f"Средние калории: {avg_calories:.0f} ккал/день\n"
        if pd.notna(avg_weight):
            response += f"Средний вес: {avg_weight:.1f} кг"
        await update.message.reply_text(response) 
    except Exception as e:
        logger.error(f"Error in show_weekly_stats: {e}")
        await update.message.reply_text("Ошибка при расчете статистики")

def setup_nutrition_handlers(application):
    application.add_handler(CommandHandler("nutrition", nutrition_command))
    application.add_handler(CommandHandler("track", track_nutrition))
    application.add_handler(CommandHandler("weight", track_weight))
    application.add_handler(CommandHandler("today", show_today_metrics))
    application.add_handler(CommandHandler("stats", show_weekly_stats))
    application.add_handler(CommandHandler("calories", calculate_calories))
    
    logger.info("Обработчики питания зарегистрированы")

if __name__ == "__main__":
    print("Тестируем handlers/nutrition.py...")
    print("Модуль nutrition готов к работе!")
