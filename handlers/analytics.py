from aiogram import Router, types
from aiogram.filters import Command
from services.database import db_manager
from services.excel_generator import ExcelReportGenerator
import logging
import os

logger = logging.getLogger(__name__)
router = Router()

excel_generator = ExcelReportGenerator(db_manager)

@router.message(Command("analys"))
async def analytics_command(message: types.Message):
    try:
        user_id = message.from_user.id
        wait_message = await message.answer("Ваш отчет скоро будет готов...")
        
        filename = await excel_generator.generate_user_report(user_id, days=30)
        
        if not filename:
            await wait_message.edit_text(
                "Недостаточно данных для отчета\n\n"
                "Добавьте данные через команды:\n"
                "• /track - питание\n"
                "• /weight - вес\n"
                "• Возвращайтесь, спустя некоторое время активного пользования ботом"
            )
            return
        
        with open(filename, 'rb') as file:
            await message.answer_document(
                types.BufferedInputFile(
                    file.read(),
                    filename=f"fitness_report_{user_id}.xlsx"
                ),
                caption="Ваш фитнес отчет готов\n\n"
                       "В отчете:\n"
                       "• Ваш прогресс\n"
                       "• История изменения веса\n"
                       "• Статистика питания"
            )
        
        await wait_message.delete()
        
        try:
            os.remove(filename)
            logger.info(f"Временный файл удален: {filename}")
        except Exception as e:
            logger.warning(f"Не удалось удалить временный файл: {e}")
            
    except Exception as e:
        logger.error(f"Ошибка в analytics_command: {e}")
        await message.answer("Ошибка при генерации отчета")

@router.message(Command("quickstats", "stats"))
async def quick_stats(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=7)
        
        if metrics.empty:
            await message.answer(
                "Быстрая статистика\n\n"
                "Данных за неделю нет\n"
                "Используйте /track и /weight чтобы начать отслеживание"
            )
            return
        
        weight_data = metrics[metrics['weight'].notna()]
        nutrition_data = metrics[metrics['calories'].notna()]
        response = "Быстрая статистика (7 дней)\n\n"
        
        if not weight_data.empty:
            current_weight = weight_data.iloc[0]['weight']
            start_weight = weight_data.iloc[-1]['weight']
            change = current_weight - start_weight
            response += f"Вес: {current_weight} кг\n"
            response += f"Прогресс: {change:+.1f} кг\n\n"
        
        if not nutrition_data.empty:
            avg_calories = nutrition_data['calories'].mean()
            avg_protein = nutrition_data['protein'].mean()
            avg_fat = nutrition_data['fat'].mean()
            avg_carbs = nutrition_data['carbs'].mean()
            
            response += "Питание:\n"
            response += f"• Среднее кол-во калорий: {avg_calories:.0f} ккал/день\n"
            response += f"• Среднее кол-во белков: {avg_protein:.0f} г/день\n"
            response += f"• Жиры: {avg_fat:.0f} г\n"
            response += f"• Углеводы: {avg_carbs:.0f} г\n\n"
        
        response += "Для полного отчета используйте /analys"
        await message.answer(response)
        
    except Exception as e:
        logger.error(f"Ошибка в quick_stats: {e}")
        await message.answer("Ошибка при получении статистики")