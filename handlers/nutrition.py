from aiogram import Router, types
from aiogram.filters import Command
from services.database import db_manager
from services.calculator import calculate_kbj
import logging
import pandas as pd

logger = logging.getLogger(__name__)
router = Router()


@router.message(Command("nutrition"))
async def nutrition_command(message: types.Message):
    help_text = (
        "🍎 <b>Управление питанием и трекингом</b>\n\n"

        "<b>Трекинг питания:</b>\n"
        "<code>/track 120 50 200 1800</code>\n"
        "где: белки жиры углеводы калории\n\n"

        "<b>Трекинг веса:</b>\n"
        "<code>/weight 85.5</code>\n\n"

        "<b>Просмотр данных:</b>\n"
        "<code>/today</code> - сегодняшние показатели\n"
        "<code>/stats</code> - статистика за неделю\n\n"

        "<b>Рекомендации:</b>\n"
        "<code>/calories</code> - расчет суточной нормы КБЖУ\n\n"

        "<b>Примеры:</b>\n"
        "• <code>/track 120 50 200 1800</code>\n"
        "• <code>/weight 85.5</code>\n"
        "• <code>/today</code>"
    )
    await message.answer(help_text)


@router.message(Command("track"))
async def track_nutrition(message: types.Message):
    try:
        args = message.text.split()[1:]

        if len(args) != 4:
            await message.answer(
                "📝 <b>Используйте формат:</b>\n"
                "<code>/track &lt;белки&gt; &lt;жиры&gt; &lt;углеводы&gt; &lt;калории&gt;</code>\n\n"
                "<b>Пример:</b>\n"
                "<code>/track 120 50 200 1800</code>"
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
                f"✅ <b>Данные сохранены!</b>\n\n"
                f"<b>Питание:</b>\n"
                f"• Белки: {protein}г\n"
                f"• Жиры: {fat}г\n"
                f"• Углеводы: {carbs}г\n"
                f"• Калории: {calories} ккал\n\n"
                f"💡 Используйте <code>/today</code> для просмотра сегодняшних данных"
            )
            await message.answer(response_text)
        else:
            await message.answer("❌ Ошибка при сохранении данных")

    except ValueError:
        await message.answer("❌ Вводите числа через пробел!\nПример: <code>/track 120 50 200 1800</code>")
    except Exception as e:
        logger.error(f"Error in track_nutrition: {e}")
        await message.answer("❌ Ошибка при сохранении")


@router.message(Command("weight"))
async def track_weight(message: types.Message):
    try:
        args = message.text.split()[1:]

        if not args:
            await message.answer("📝 <b>Укажите вес:</b>\n<code>/weight 85.5</code>")
            return

        weight = float(args[0])
        user_id = message.from_user.id

        if weight < 30 or weight > 300:
            await message.answer("❌ Укажите реальный вес (30-300 кг)")
            return

        success = await db_manager.add_metric(user_id=user_id, weight=weight)

        if success:
            await message.answer(f"✅ <b>Вес {weight} кг сохранен!</b>")
        else:
            await message.answer("❌ Ошибка сохранения веса")

    except ValueError:
        await message.answer("❌ Введите число:\n<code>/weight 85.5</code>")
    except Exception as e:
        logger.error(f"Error in track_weight: {e}")
        await message.answer("❌ Ошибка при сохранении веса")


@router.message(Command("today"))
async def show_today_metrics(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=1)

        if metrics.empty:
            await message.answer("📭 <b>Сегодня еще нет записей</b>\n\n"
                                 "Используйте:\n"
                                 "• <code>/track</code> - для питания\n"
                                 "• <code>/weight</code> - для веса")
            return

        today_data = metrics.iloc[0]
        response = "📅 <b>Сегодняшние показатели:</b>\n\n"

        if pd.notna(today_data['weight']):
            response += f"<b>Вес:</b> {today_data['weight']} кг\n\n"

        if pd.notna(today_data['calories']):
            response += "<b>Питание:</b>\n"
            response += f"• Белки: {today_data['protein']}г\n"
            response += f"• Жиры: {today_data['fat']}г\n"
            response += f"• Углеводы: {today_data['carbs']}г\n"
            response += f"• Калории: {today_data['calories']} ккал\n\n"

        response += "💡 Используйте <code>/track</code> для добавления данных"

        await message.answer(response)
    except Exception as e:
        logger.error(f"Error in show_today_metrics: {e}")
        await message.answer("❌ Ошибка при получении данных")


@router.message(Command("calories"))
async def calculate_calories(message: types.Message):
    """Расчет КБЖУ на основе данных анкеты"""
    try:
        user_id = message.from_user.id
        user = await db_manager.get_user(user_id)

        if not user:
            await message.answer(
                "📋 <b>Сначала заполните анкету!</b>\n\n"
                "Используйте <code>/questionnaire</code>\n"
                "чтобы я мог рассчитать вашу норму КБЖУ"
            )
            return

        # Рассчитываем КБЖУ
        kbju = calculate_kbj(
            weight=user.get('weight', 70),
            height=user.get('height', 175),
            age=user.get('age', 25),
            gender=user.get('gender', 'мужчина'),
            activity_level=user.get('activity_level', 'средняя'),
            goal=user.get('goal', 'поддержание')
        )

        response = (
            f"🔥 <b>Ваша суточная норма КБЖУ:</b>\n\n"
            f"<b>Для цели:</b> {user.get('goal', 'поддержание')}\n\n"
            f"<b>Калории:</b> {kbju['calories']} ккал\n"
            f"<b>Белки:</b> {kbju['protein']} г\n"
            f"<b>Жиры:</b> {kbju['fat']} г\n"
            f"<b>Углеводы:</b> {kbju['carbs']} г\n\n"

            f"💡 <b>Рекомендации:</b>\n"
            f"• Треките питание: <code>/track 120 50 200 1800</code>\n"
            f"• Следите за весом: <code>/weight 85.5</code>\n"
            f"• Смотрите прогресс: <code>/stats</code>\n\n"

            f"📊 Для подробной статистики: <code>/analytics</code>"
        )

        await message.answer(response)

    except Exception as e:
        logger.error(f"Error in calculate_calories: {e}")
        await message.answer("❌ Ошибка при расчете КБЖУ")


@router.message(Command("weekly_stats"))
async def show_weekly_stats(message: types.Message):
    try:
        user_id = message.from_user.id
        metrics = await db_manager.get_user_metrics_df(user_id, days=7)

        if metrics.empty:
            await message.answer("📭 <b>За неделю нет данных для статистики</b>\n\n"
                                 "Используйте:\n"
                                 "• <code>/track</code> - питание\n"
                                 "• <code>/weight</code> - вес")
            return

        avg_calories = metrics['calories'].mean()
        avg_weight = metrics['weight'].mean()

        response = f"📊 <b>Статистика за 7 дней:</b>\n\n"
        response += f"<b>Записей:</b> {len(metrics)}\n\n"

        if pd.notna(avg_calories):
            response += f"<b>Средние калории:</b> {avg_calories:.0f} ккал/день\n"

        if pd.notna(avg_weight):
            response += f"<b>Средний вес:</b> {avg_weight:.1f} кг\n\n"

        # Добавляем динамику веса если есть
        weight_data = metrics[metrics['weight'].notna()]
        if len(weight_data) >= 2:
            start_weight = weight_data.iloc[-1]['weight']
            current_weight = weight_data.iloc[0]['weight']
            change = current_weight - start_weight
            response += f"<b>Прогресс веса:</b> {change:+.1f} кг\n\n"

        response += "💡 Используйте <code>/analytics</code> для полного отчета в Excel"

        await message.answer(response)
    except Exception as e:
        logger.error(f"Error in show_weekly_stats: {e}")
        await message.answer("❌ Ошибка при расчете статистики")