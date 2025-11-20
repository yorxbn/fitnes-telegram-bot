from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from services.database import DatabaseManager
from services.excel_generator import ExcelReportGenerator
import logging
import os
logger = logging.getLogger(__name__)
db = DatabaseManager() #экземпляр базы данных и генератора отчета
excel_generator = ExcelReportGenerator(db)
async def analytics_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        wait_message = await update.message.reply_text("ваш отчет скоро будет готов") #вейтмесседж пользователю при команде о получении отчета
        filename = excel_generator.generate_user_report(user_id, days=30)
        if not filename:
            await wait_message.edit_text( #вейтмесседж при недостаточных отчетах для отчета или неполного цикла
                "недостаточно данных для отчета\n\n"
                "добавьте данные через команды:\n"
                "• /track - питание\n"  
                "• /weight - вес\n"
                "• возвращайтесь, спустя некоторое время активного пользования ботом"
            )
            return
        with open(filename, 'rb') as file:
            await update.message.reply_document(
                document=file,
                filename=f"fitness_report_{user_id}.xlsx",
                caption="ваш фитнесс отчет готов\n\n"
                       "В отчете:\n"
                       "• ваш прогресс\n" 
                       "• история изменения веса\n"
                       "• статистика питания"
            )
        await wait_message.delete() #удаление вейтмесседжа "генерирую"
        try: #очищение временного афйла
            os.remove(filename)
            logger.info(f"временный файл удален: {filename}")
        except Exception as e:
            logger.warning(f"не удалось удалить временный файл: {e}")
    except Exception as e:
        logger.error(f"ошибка в analytics_command: {e}")
        await update.message.reply_text("ошибка при генерации отчета")

        #короткая семидневная статистика 
async def quick_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id= update.effective_user.id
        metrics= db.get_user_metrics(user_id, days=7)
        if metrics.empty:
            await update.message.reply_text("нет данных за неделю")
            await update.message.reply_text(
                "быстрая статистика\n\n"
                "данных за неделю нет\n"
                "используйте /track и /weight чтобы начать отслеживание")
            return
        weight_data = metrics[metrics['weight'].notna()] #подсчет статикстики
        nutrition_data = metrics[metrics['calories'].notna()]
        response = "быстрая статистика (7 дней)\n\n"

        if not weight_data.empty:
            current_weight= weight_data.iloc[0]['weight'] #считаем прогресс за неделю
            start_weight= weight_data.iloc[-1]['weight']
            change = current_weight - start_weight
            response += f"вес: {current_weight} кг\n" #ответ пользователю
            response += f"прогресс: {change:+.1f} кг\n\n"
        if not nutrition_data.empty:
            avg_calories =nutrition_data['calories'].mean() #считаем статистику по кбжу
            avg_protein = nutrition_data['protein'].mean()
            avg_fat = nutrition_data['fat'].mean()
            avg_carbs= nutrition_data['carbs'].mean()
            response += "питание:\n"
            response+=f"•среднее колво калорий: {avg_calories:.0f} ккал/день\n" #выдаем статистику
            response +=f"•среднее колво белков: {avg_protein:.0f} г/день\n"
            response+=f"• жиры: {avg_fat:.0f} г\n"
            response+=f"• углеводы: {avg_carbs:.0f} г\n\n"
        response += "для полного отчета обратитесь к разработчику @yorxban для получения скрытой команды"
        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f"ошибка в quick_stats: {e}")
        await update.message.reply_text("ошибка при получении статистики")

def setup_analytics_handlers(application): #гистрирация обработчиков аналитики в приложении
    application.add_handler(CommandHandler("analys", analytics_command))
    application.add_handler(CommandHandler("quickstats", quick_stats))
    application.add_handler(CommandHandler("stats", quick_stats))
    logger.info("обработчики аналитики зарегистрированы")
