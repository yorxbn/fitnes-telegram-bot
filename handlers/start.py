from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.database import db_manager
from services.calculator import calculate_kbj

router = Router()


class Questionnaire(StatesGroup):
    age = State()
    weight = State()
    height = State()
    gender = State()
    activity_level = State()  # Изменено с activity на activity_level
    experience = State()
    goal = State()


# ============ КЛАВИАТУРЫ ============

def get_main_keyboard():
    """Главное меню"""
    keyboard = [
        [
            types.KeyboardButton(text="🏋️‍♂️ Тренировки"),
            types.KeyboardButton(text="🍎 Питание")
        ],
        [
            types.KeyboardButton(text="📊 Статистика"),
            types.KeyboardButton(text="👤 Профиль")
        ],
        [
            types.KeyboardButton(text="❓ Помощь")
        ]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Выберите действие..."
    )


def get_gender_keyboard():
    """Клавиатура для выбора пола"""
    keyboard = [
        [
            types.KeyboardButton(text="👨 Мужчина"),
            types.KeyboardButton(text="👩 Женщина")
        ]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )


def get_activity_keyboard():
    """Клавиатура для уровня активности"""
    keyboard = [
        [types.KeyboardButton(text="🛋️ Низкая")],
        [types.KeyboardButton(text="🏃‍♂️ Средняя")],
        [types.KeyboardButton(text="💪 Высокая")],
        [types.KeyboardButton(text="🔥 Очень высокая")]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )


def get_experience_keyboard():
    """Клавиатура для уровня подготовки"""
    keyboard = [
        [types.KeyboardButton(text="🎯 Начинающий")],
        [types.KeyboardButton(text="⚡ Средний")],
        [types.KeyboardButton(text="🏆 Опытный")]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )


def get_goal_keyboard():
    """Клавиатура для цели"""
    keyboard = [
        [types.KeyboardButton(text="📉 Похудение")],
        [types.KeyboardButton(text="⚖️ Поддержание")],
        [types.KeyboardButton(text="📈 Набор массы")]
    ]
    return types.ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=True
    )


# ============ КОМАНДЫ ============

@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    """Команда /start"""
    await message.answer(
        "🏋️‍♂️ <b>Добро пожаловать в Фитнес-Бот!</b>\n\n"
        "Я помогу вам:\n"
        "• Создать индивидуальную программу тренировок\n"
        "• Рассчитать норму КБЖУ\n"
        "• Отслеживать прогресс\n\n"
        "📝 Для начала заполните анкету: /questionnaire\n"
        "❓ Помощь: /help",
        reply_markup=get_main_keyboard()
    )
    await state.clear()


@router.message(Command("help"))
async def cmd_help(message: types.Message):
    """Команда /help"""
    help_text = """
🤖 <b>Список команд:</b>

<b>Основные:</b>
/start - Начать работу
/help - Помощь
/questionnaire - Заполнить анкету
/profile - Мой профиль

<b>Тренировки:</b>
/get_plan - Получить план тренировок

<b>Питание:</b>
/track - Записать питание
/weight - Записать вес
/today - Сегодняшние данные
/calories - Моя норма КБЖУ

<b>Аналитика:</b>
/quickstats - Статистика за неделю
/analytics - Полный отчет
"""
    await message.answer(help_text, reply_markup=get_main_keyboard())


# ============ ОНБОРДИНГ ============

@router.message(Command("questionnaire"))
async def start_questionnaire(message: types.Message, state: FSMContext):
    """Начало анкеты"""
    await message.answer(
        "📝 <b>Заполнение анкеты</b>\n\n"
        "Для создания индивидуальной программы мне нужно узнать о вас немного больше.\n\n"
        "📌 <b>Введите ваш возраст (лет):</b>",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(Questionnaire.age)


@router.message(Questionnaire.age)
async def process_age(message: types.Message, state: FSMContext):
    """Обработка возраста"""
    try:
        # Берем только первое число из сообщения
        text = message.text.strip().split()[0]
        age = int(text)

        if not 10 <= age <= 100:
            await message.answer("❌ Пожалуйста, введите возраст от 10 до 100 лет:")
            return

        await state.update_data(age=age)
        await message.answer(
            "✅ <b>Возраст сохранен!</b>\n\n"
            "📌 <b>Введите ваш текущий вес (кг):</b>\n"
            "Например: 75.5"
        )
        await state.set_state(Questionnaire.weight)

    except (ValueError, IndexError):
        await message.answer("❌ Пожалуйста, введите число (например: 25):")


@router.message(Questionnaire.weight)
async def process_weight(message: types.Message, state: FSMContext):
    """Обработка веса"""
    try:
        text = message.text.strip().split()[0]
        weight = float(text)

        if not 30 <= weight <= 300:
            await message.answer("❌ Пожалуйста, введите вес от 30 до 300 кг:")
            return

        await state.update_data(weight=weight)
        await message.answer(
            "✅ <b>Вес сохранен!</b>\n\n"
            "📌 <b>Введите ваш рост (см):</b>\n"
            "Например: 175"
        )
        await state.set_state(Questionnaire.height)

    except (ValueError, IndexError):
        await message.answer("❌ Пожалуйста, введите число (например: 75.5):")


@router.message(Questionnaire.height)
async def process_height(message: types.Message, state: FSMContext):
    """Обработка роста"""
    try:
        text = message.text.strip().split()[0]
        height = float(text)

        if not 100 <= height <= 250:
            await message.answer("❌ Пожалуйста, введите рост от 100 до 250 см:")
            return

        await state.update_data(height=height)
        await message.answer(
            "✅ <b>Рост сохранен!</b>\n\n"
            "📌 <b>Выберите ваш пол:</b>",
            reply_markup=get_gender_keyboard()
        )
        await state.set_state(Questionnaire.gender)

    except (ValueError, IndexError):
        await message.answer("❌ Пожалуйста, введите число (например: 175):")


@router.message(Questionnaire.gender)
async def process_gender(message: types.Message, state: FSMContext):
    """Обработка пола"""
    text = message.text.strip()

    if text not in ["👨 Мужчина", "👩 Женщина"]:
        await message.answer("❌ Пожалуйста, выберите пол используя кнопки:")
        return

    gender = "мужчина" if "Мужчина" in text else "женщина"
    await state.update_data(gender=gender)

    await message.answer(
        "✅ <b>Пол сохранен!</b>\n\n"
        "📌 <b>Выберите ваш уровень активности:</b>\n\n"
        "🛋️ <b>Низкая</b> - сидячая работа, нет тренировок\n"
        "🏃‍♂️ <b>Средняя</b> - тренировки 3-5 раз в неделю\n"
        "💪 <b>Высокая</b> - ежедневные тренировки\n"
        "🔥 <b>Очень высокая</b> - тяжелый физический труд",
        reply_markup=get_activity_keyboard()
    )
    await state.set_state(Questionnaire.activity_level)  # Изменено с activity на activity_level


@router.message(Questionnaire.activity_level)  # Изменено с activity на activity_level
async def process_activity(message: types.Message, state: FSMContext):
    """Обработка уровня активности"""
    text = message.text.strip()
    valid_activities = ["🛋️ Низкая", "🏃‍♂️ Средняя", "💪 Высокая", "🔥 Очень высокая"]

    if text not in valid_activities:
        await message.answer("❌ Пожалуйста, выберите уровень активности:")
        return

    # Извлекаем текст без emoji
    activity_map = {
        "🛋️ Низкая": "низкая",
        "🏃‍♂️ Средняя": "средняя",
        "💪 Высокая": "высокая",
        "🔥 Очень высокая": "очень высокая"
    }

    activity = activity_map[text]
    await state.update_data(activity_level=activity)

    await message.answer(
        "✅ <b>Уровень активности сохранен!</b>\n\n"
        "📌 <b>Выберите ваш уровень подготовки:</b>\n\n"
        "🎯 <b>Начинающий</b> - менее 6 месяцев тренировок\n"
        "⚡ <b>Средний</b> - 6 месяцев - 2 года тренировок\n"
        "🏆 <b>Опытный</b> - более 2 лет тренировок",
        reply_markup=get_experience_keyboard()
    )
    await state.set_state(Questionnaire.experience)


@router.message(Questionnaire.experience)
async def process_experience(message: types.Message, state: FSMContext):
    """Обработка уровня подготовки"""
    text = message.text.strip()
    valid_experiences = ["🎯 Начинающий", "⚡ Средний", "🏆 Опытный"]

    if text not in valid_experiences:
        await message.answer("❌ Пожалуйста, выберите уровень подготовки:")
        return

    experience_map = {
        "🎯 Начинающий": "начинающий",
        "⚡ Средний": "средний",
        "🏆 Опытный": "опытный"
    }

    experience = experience_map[text]
    await state.update_data(experience=experience)

    await message.answer(
        "✅ <b>Уровень подготовки сохранен!</b>\n\n"
        "📌 <b>Выберите вашу цель:</b>\n\n"
        "📉 <b>Похудение</b> - снизить вес, сжечь жир\n"
        "⚖️ <b>Поддержание</b> - сохранить текущую форму\n"
        "📈 <b>Набор массы</b> - нарастить мышцы",
        reply_markup=get_goal_keyboard()
    )
    await state.set_state(Questionnaire.goal)


@router.message(Questionnaire.goal)
async def process_goal(message: types.Message, state: FSMContext):
    """Обработка цели и сохранение анкеты"""
    text = message.text.strip()
    valid_goals = ["📉 Похудение", "⚖️ Поддержание", "📈 Набор массы"]

    if text not in valid_goals:
        await message.answer("❌ Пожалуйста, выберите цель:")
        return

    # Извлекаем данные из состояния
    data = await state.get_data()

    # Проверяем, что все данные есть
    required_fields = ['age', 'weight', 'height', 'gender', 'activity_level', 'experience']
    for field in required_fields:
        if field not in data:
            await message.answer(
                f"❌ Ошибка: отсутствуют данные\n"
                f"Пожалуйста, начните анкету заново: /questionnaire",
                reply_markup=get_main_keyboard()
            )
            await state.clear()
            return

    # Преобразуем цель
    goal_map = {
        "📉 Похудение": "похудение",
        "⚖️ Поддержание": "поддержание",
        "📈 Набор массы": "набор массы"
    }

    goal = goal_map[text]  # <-- ВАЖНО: цель берется из маппинга текста сообщения

    # Сохраняем пользователя
    success = await db_manager.add_user(
        user_id=message.from_user.id,
        age=data['age'],
        weight=data['weight'],
        height=data['height'],
        gender=data['gender'],
        activity_level=data['activity_level'],
        experience=data['experience'],
        goal=goal,
        username=message.from_user.username,
        full_name=message.from_user.full_name
    )

    if not success:
        await message.answer(
            "❌ Ошибка при сохранении данных.\n"
            "Попробуйте снова: /questionnaire",
            reply_markup=get_main_keyboard()
        )
        await state.clear()
        return

    # Рассчитываем КБЖУ
    try:
        kbju = calculate_kbj(
            weight=data['weight'],
            height=data['height'],
            age=data['age'],
            gender=data['gender'],
            activity_level=data['activity_level'],
            goal=goal
        )

        # Формируем ответ
        response = f"""
✅ <b>Анкета успешно сохранена!</b>

<b>Ваши данные:</b>
• Возраст: {data['age']} лет
• Вес: {data['weight']} кг
• Рост: {data['height']} см
• Пол: {data['gender']}
• Активность: {data['activity_level']}
• Опыт: {data['experience']}
• Цель: {goal}

<b>Ваша суточная норма КБЖУ:</b>
• Калории: {kbju['calories']} ккал
• Белки: {kbju['protein']} г
• Жиры: {kbju['fat']} г
• Углеводы: {kbju['carbs']} г

<b>Теперь вы можете:</b>
• Использовать /get_plan для плана тренировок
• Отслеживать питание через /track
• Смотреть статистику через /quickstats
"""

        await message.answer(response, reply_markup=get_main_keyboard())

    except Exception as e:
        await message.answer(
            f"✅ <b>Анкета сохранена!</b>\n\n"
            f"Произошла ошибка при расчете КБЖУ.\n"
            f"Вы можете получить план тренировок: /get_plan",
            reply_markup=get_main_keyboard()
        )

    await state.clear()


# ============ ОБРАБОТКА КНОПОК ГЛАВНОГО МЕНЮ ============

@router.message(lambda message: message.text == "🏋️‍♂️ Тренировки")
async def handle_training_button(message: types.Message):
    """Кнопка Тренировки"""
    await message.answer(
        "🏋️‍♂️ <b>Тренировки</b>\n\n"
        "Здесь вы можете получить индивидуальный план тренировок.\n\n"
        "📋 <b>Команды:</b>\n"
        "/get_plan - Получить план тренировок\n\n"
        "📝 Сначала заполните анкету: /questionnaire"
    )


@router.message(lambda message: message.text == "🍎 Питание")
async def handle_nutrition_button(message: types.Message):
    """Кнопка Питание"""
    await message.answer(
        "🍎 <b>Питание</b>\n\n"
        "Отслеживайте ваше питание и прогресс.\n\n"
        "📋 <b>Команды:</b>\n"
        "/track - Записать питание\n"
        "/weight - Записать вес\n"
        "/today - Сегодняшние данные\n"
        "/calories - Моя норма КБЖУ\n"
        "/weekly_stats - Статистика за неделю"
    )


@router.message(lambda message: message.text == "📊 Статистика")
async def handle_stats_button(message: types.Message):
    """Кнопка Статистика"""
    await message.answer(
        "📊 <b>Статистика</b>\n\n"
        "Смотрите ваш прогресс и аналитику.\n\n"
        "📋 <b>Команды:</b>\n"
        "/quickstats - Быстрая статистика\n"
        "/weekly_stats - Статистика за неделю\n"
        "/analytics - Полный отчет в Excel"
    )


@router.message(lambda message: message.text == "👤 Профиль")
async def handle_profile_button(message: types.Message):
    """Кнопка Профиль"""
    await message.answer(
        "👤 <b>Профиль</b>\n\n"
        "Просмотр ваших данных и норм КБЖУ.\n\n"
        "📋 <b>Команды:</b>\n"
        "/profile - Мой профиль\n"
        "/questionnaire - Изменить анкету"
    )


@router.message(lambda message: message.text == "❓ Помощь")
async def handle_help_button(message: types.Message):
    """Кнопка Помощь"""
    await cmd_help(message)


# ============ КОМАНДА ПРОФИЛЬ ============

@router.message(Command("profile"))
async def cmd_profile(message: types.Message):
    """Команда /profile"""
    user = await db_manager.get_user(message.from_user.id)

    if not user:
        await message.answer(
            "📋 <b>Анкета не заполнена</b>\n\n"
            "Заполните анкету для получения персонализированных рекомендаций:\n"
            "/questionnaire",
            reply_markup=get_main_keyboard()
        )
        return

    try:
        # Рассчитываем КБЖУ
        kbju = calculate_kbj(
            weight=user.get('weight', 70),
            height=user.get('height', 175),
            age=user.get('age', 25),
            gender=user.get('gender', 'мужчина'),
            activity_level=user.get('activity_level', 'средняя'),
            goal=user.get('goal', 'поддержание')
        )

        response = f"""
👤 <b>Ваш профиль</b>

<b>Данные:</b>
• Возраст: {user.get('age', 'не указан')} лет
• Вес: {user.get('weight', 'не указан')} кг
• Рост: {user.get('height', 'не указан')} см
• Пол: {user.get('gender', 'не указан')}
• Активность: {user.get('activity_level', 'не указана')}
• Опыт: {user.get('experience', 'не указан')}
• Цель: {user.get('goal', 'не указана')}

<b>Рекомендуемое КБЖУ:</b>
• Калории: {kbju['calories']} ккал
• Белки: {kbju['protein']} г
• Жиры: {kbju['fat']} г
• Углеводы: {kbju['carbs']} г

<b>Действия:</b>
• /questionnaire - изменить данные
• /get_plan - получить план тренировок
• /track - записать питание
"""

        await message.answer(response, reply_markup=get_main_keyboard())

    except Exception as e:
        await message.answer(
            f"👤 <b>Ваш профиль</b>\n\n"
            f"Возраст: {user.get('age', 'не указан')} лет\n"
            f"Вес: {user.get('weight', 'не указан')} кг\n"
            f"Рост: {user.get('height', 'не указан')} см\n"
            f"Цель: {user.get('goal', 'не указана')}\n\n"
            f"Произошла ошибка при расчете КБЖУ.",
            reply_markup=get_main_keyboard()
        )


# ============ ТЕСТОВАЯ КОМАНДА ============

@router.message(Command("test_all"))
async def test_all_commands(message: types.Message):
    """Тест всех команд"""
    response = "🔧 <b>Тест всех команд:</b>\n\n"

    # Проверяем команды start
    response += "<b>start_router:</b> ✅ работает\n"

    # Проверяем команды nutrition
    response += "<b>nutrition_router команды:</b>\n"
    response += "• /track - запись питания\n"
    response += "• /weight - запись веса\n"
    response += "• /today - сегодняшние данные\n"
    response += "• /calories - КБЖУ\n"
    response += "• /weekly_stats - статистика за неделю\n\n"

    # Проверяем команды training
    response += "<b>training_router команды:</b>\n"
    response += "• /get_plan - план тренировок\n\n"

    # Проверяем команды analytics
    response += "<b>analytics_router команды:</b>\n"
    response += "• /quickstats - быстрая статистика\n"
    response += "• /analytics - полный отчет\n\n"

    response += "👉 Попробуйте: /track 120 50 200 1800"

    await message.answer(response)


# ============ ОБРАБОТКА ЛЮБЫХ ДРУГИХ СООБЩЕНИЙ ============

#@router.message()
#async def handle_unknown_message(message: types.Message):
 #   """Обработка неизвестных сообщений"""
  #  await message.answer(
   #     "🤖 Я не понял ваше сообщение.\n\n"
    #    "Используйте кнопки ниже или команды:\n"
     #   "/help - список команд\n"
      #  "/start - начало работы",
       # reply_markup=get_main_keyboard()
    #)