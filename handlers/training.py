from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.database import db_manager
from services.ai_client import AIClient
import logging

logger = logging.getLogger(__name__)
router = Router()

# Создаем клиент для AI
try:
    ai_client = AIClient()
    logger.info("AI клиент инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации AI клиента: {e}")
    ai_client = None


class TrainingOptions(StatesGroup):
    waiting_for_location = State()
    waiting_for_days = State()


@router.message(Command("get_plan"))
async def get_training_plan_command(message: types.Message, state: FSMContext):
    """Получить индивидуальный план тренировок"""

    # Проверяем, заполнена ли анкета
    user = await db_manager.get_user(message.from_user.id)
    if not user:
        await message.answer(
            "📋 Сначала заполните анкету через /questionnaire\n"
            "чтобы я мог создать индивидуальный план тренировок для вас!"
        )
        return

    # Проверяем доступность AI
    if ai_client is None:
        await message.answer(
            "❌ Сейчас генератор тренировок временно недоступен.\n"
            "Попробуйте позже или обратитесь к администратору."
        )
        return

    # Спрашиваем место тренировок
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="🏠 Дома")],
            [types.KeyboardButton(text="🏋️‍♂️ Зал")],
            [types.KeyboardButton(text="🏃‍♂️ Улица")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        "📍 <b>Где вы планируете тренироваться?</b>\n\n"
        "Это поможет создать подходящую программу упражнений.",
        reply_markup=keyboard
    )
    await state.set_state(TrainingOptions.waiting_for_location)


@router.message(TrainingOptions.waiting_for_location)
async def process_training_location(message: types.Message, state: FSMContext):
    """Обработка выбора места тренировок"""
    location = message.text.strip()
    valid_locations = ["🏠 Дома", "🏋️‍♂️ Зал", "🏃‍♂️ Улица"]

    if location not in valid_locations:
        await message.answer("❌ Пожалуйста, выберите один из предложенных вариантов:")
        return

    await state.update_data(location=location)

    # Спрашиваем дни тренировок
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Пн, Ср, Пт")],
            [types.KeyboardButton(text="Вт, Чт, Сб")],
            [types.KeyboardButton(text="Пн, Вт, Ср, Чт, Пт")],
            [types.KeyboardButton(text="Индивидуально")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        "📅 <b>Какие дни удобны для тренировок?</b>\n\n"
        "Выберите один из вариантов или 'Индивидуально' для выбора конкретных дней.",
        reply_markup=keyboard
    )
    await state.set_state(TrainingOptions.waiting_for_days)


@router.message(TrainingOptions.waiting_for_days)
async def process_training_days(message: types.Message, state: FSMContext):
    """Обработка выбора дней тренировок и генерация плана"""
    training_days = message.text.strip()

    # Получаем все данные из состояния
    user_data = await state.get_data()
    location = user_data.get('location', '🏋️‍♂️ Зал')

    # Получаем данные пользователя из БД (еще раз, для надежности)
    user = await db_manager.get_user(message.from_user.id)
    if not user:
        await message.answer(
            "❌ Ошибка: данные пользователя не найдены\n"
            "Заполните анкету: /questionnaire",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.clear()
        return

    # Проверяем доступность AI
    if ai_client is None:
        await message.answer(
            "❌ Сейчас генератор тренировок временно недоступен.\n"
            "Попробуйте позже.",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.clear()
        return

    # Отправляем сообщение о генерации
    wait_msg = await message.answer(
        "🔄 <b>Генерирую индивидуальный план тренировок...</b>\n\n"
        "Это займет несколько секунд.",
        reply_markup=types.ReplyKeyboardRemove()
    )

    try:
        # Создаем промпт для AI
        prompt = f"""
        Создай детальный план тренировок для пользователя Telegram бота.

        **ДАННЫЕ ПОЛЬЗОВАТЕЛЯ:**
        - Цель: {user.get('goal', 'поддержание')}
        - Вес: {user.get('weight', 70)} кг
        - Рост: {user.get('height', 175)} см
        - Возраст: {user.get('age', 25)} лет
        - Пол: {user.get('gender', 'мужчина')}
        - Уровень подготовки: {user.get('experience', 'средний')}
        - Место тренировок: {location}
        - Дни тренировок: {training_days}

        **ТРЕБОВАНИЯ:**
        1. План должен соответствовать цели пользователя
        2. Учитывать место тренировок (дома/зал/улица)
        3. Учитывать уровень подготовки
        4. Включить разминку и заминку
        5. Дать рекомендации по технике
        6. Формат: Telegram (используй emoji, markdown)

        **ФОРМАТ ОТВЕТА:**
        Начни с краткого описания плана.
        Затем детали по дням.
        В конце общие рекомендации.

        **НЕ ИСПОЛЬЗУЙ:** медицинские советы, рекомендации по питанию (только тренировки).
        """

        # Генерируем план через AI
        training_plan = await ai_client.generate_training_plan(prompt)

        # ИСПРАВЛЕНО: Удаляем сообщение "загрузка" и отправляем новое
        try:
            await wait_msg.delete()
        except:
            pass  # Игнорируем ошибку если сообщение уже удалено

        # Отправляем результат
        await message.answer(
            f"✅ <b>Ваш индивидуальный план тренировок готов!</b>\n\n"
            f"<b>📍 Место:</b> {location}\n"
            f"<b>📅 Дни:</b> {training_days}\n\n"
            f"{training_plan[:3500]}\n\n"  # Ограничиваем длину для Telegram
            f"💪 <b>Начинайте тренироваться!</b>"
        )

    except Exception as e:
        logger.error(f"Ошибка генерации плана: {e}", exc_info=True)
        
        # ИСПРАВЛЕНО: Удаляем сообщение "загрузка" и отправляем ошибку
        try:
            await wait_msg.delete()
        except:
            pass
        
        await message.answer(
            "❌ <b>Не удалось сгенерировать план тренировок.</b>\n\n"
            "Возможные причины:\n"
            "1. Проблема с подключением к AI\n"
            "2. Не хватает данных о пользователе\n"
            "3. Ошибка в запросе\n\n"
            "Попробуйте позже или обратитесь к администратору."
        )

    await state.clear()


@router.message(Command("training_info"))
async def training_info_command(message: types.Message):
    """Информация о тренировках"""
    info_text = """
🏋️‍♂️ <b>ТРЕНИРОВКИ</b>

<b>Доступные команды:</b>
/get_plan - Получить индивидуальный план тренировок

<b>Как работает генератор:</b>
1. Заполните анкету (/questionnaire)
2. Выберите место тренировок (дом/зал/улица)
3. Выберите удобные дни
4. Получите готовый план!

<b>Что включает план:</b>
• Упражнения с описанием
• Количество подходов и повторений
• Рекомендации по технике
• Разминку и заминку
• Прогрессию нагрузок
    """
    await message.answer(info_text)


@router.message(Command("test_training"))
async def test_training_command(message: types.Message):
    """Тестовая команда для проверки работы роутера"""
    await message.answer("✅ Роутер тренировок работает корректно!")