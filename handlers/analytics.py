from aiogram import Router, types
from aiogram.filters import Command
from services.database import db_manager
from services.excel_generator import ExcelReportGenerator
import logging
import os

logger = logging.getLogger(__name__)
router = Router()

excel_generator = ExcelReportGenerator(db_manager)


@router.message(Command("analytics"))  # Исправляем с "analys" на "analytics"
async def analytics_command(message: types.Message):
    try:
        user_id = message.from_user.id
        wait_message = await message.answer("📊 <b>Готовлю ваш отчет...</b>\nЭто займет несколько секунд.")

        filename = await excel_generator.generate_user_report(user_id, days=30)

        if not filename:
            await wait_message.edit_text(
                "📭 <b>Недостаточно данных для отчета</b>\n\n"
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
                caption="✅ <b>Ваш фитнес отчет готов!</b>\n\n"
                        "<b>В отчете:</b>\n"
                        "• Ваш прогресс по весу\n"
                        "• Статистика питания\n"
                        "• Детализированные данные"
            )

        await wait_message.delete()

        try:
            os.remove(filename)
            logger.info(f"Временный файл удален: {filename}")
        except Exception as e:
            logger.warning(f"Не удалось удалить временный файл: {e}")

    except Exception as e:
        logger.error(f"Ошибка в analytics_command: {e}")
        await message.answer("❌ Ошибка при генерации отчета")


@router.message(Command("quickstats", "stats"))
async def quick_stats(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=7)

        if metrics.empty:
            await message.answer(
                "📊 <b>Быстрая статистика</b>\n\n"
                "Данных за неделю нет\n\n"
                "Используйте команды:\n"
                "• /track - для записи питания\n"
                "• /weight - для записи веса\n"
                "чтобы начать отслеживание"
            )
            return

        weight_data = metrics[metrics['weight'].notna()]
        nutrition_data = metrics[metrics['calories'].notna()]

        response = "📊 <b>Быстрая статистика (7 дней)</b>\n\n"

        if not weight_data.empty:
            current_weight = weight_data.iloc[0]['weight']
            start_weight = weight_data.iloc[-1]['weight']
            change = current_weight - start_weight

            response += f"<b>Вес:</b> {current_weight} кг\n"
            response += f"<b>Прогресс:</b> {change:+.1f} кг\n\n"

        if not nutrition_data.empty:
            avg_calories = nutrition_data['calories'].mean()
            avg_protein = nutrition_data['protein'].mean()
            avg_fat = nutrition_data['fat'].mean()
            avg_carbs = nutrition_data['carbs'].mean()

            response += "<b>Среднее питание за день:</b>\n"
            response += f"• Калории: {avg_calories:.0f} ккал\n"
            response += f"• Белки: {avg_protein:.0f} г\n"
            response += f"• Жиры: {avg_fat:.0f} г\n"
            response += f"• Углеводы: {avg_carbs:.0f} г\n\n"

        response += "Для полного отчета используйте /analytics"
        await message.answer(response)

    except Exception as e:
        logger.error(f"Ошибка в quick_stats: {e}")
        await message.answer("❌ Ошибка при получении статистики")