# fitnes-telegram-bot
Документация по коду
1. .папка idea:
  Папка .idea создаётся средой разработки JetBrains (IntelliJ IDEA, PyCharm, WebStorm, Android Studio и др.). Она содержит конфигурационные файлы проекта, специфичные для вашей локальной настройки IDE.
  Содержит личные настройки. У другого разработчика могут быть другие пути к SDK или предпочитаемый стиль кода.
  Содержит временные/служебные файлы. Они часто меняются и бесполезны для других.
  Может генерироваться автоматически. При открытии проекта в IntelliJ IDEA папка создастся заново с корректными настройками для данного         компьютера. Это файлы ванька, которые пайчарм создал сам.
2. папка Data, сюда сохраняются эксель отчеты пользователя, краткая аналитика за 7 дней и за месяц.
3. Папка handlers(обработчики):

   analytics.py:
   
   Это модуль с обработчиками команд для Telegram-бота на aiogram 3.x, который предоставляет пользователям аналитику по их фитнес-данным.
   Создание маршрутизатора (Router) - router = Router() - объект для группировки обработчиков команд
  Логгер - для записи ошибок и информации
  Экземпляр генератора отчетов - excel_generator, которому передается менеджер базы данных 
  Импорт зависимостей:
  aiogram - фреймворк для Telegram ботов
  Command - фильтр для обработки команд
  Собственные сервисы: БД и генератор Excel
  Аннотация @router.message регистрирует функцию как обработчик сообщений, а Command("analytics") фильтрует только сообщения с командой /analytics.
  Получаем ID пользователя из сообщения
Отправляем временное сообщение "ожидания" для обратной связи
Асинхронно вызываем генератор отчетов
Передаем: ID пользователя и период в 30 дней
Возвращается путь к временному файлу Excel
Если filename пустой/None → данных недостаточно
Редактируем сообщение "ожидания" в сообщение об ошибке
Выходим из функции
Открываем сгенерированный Excel-файл в бинарном режиме
Используем BufferedInputFile для создания объекта файла в памяти
answer_document отправляет файл как документ в Telegram
Добавляем поясняющую подпись;
Удаляем сообщение "ожидания"
Пытаемся удалить временный файл с диска
Логируем результат удаления
Ловим любые исключения в основном блоке try
Логируем детали ошибки
Уведомляем пользователя об общей ошибке

Команды /quickstats и /stats
Получаем метрики пользователя за 7 дней
Данные возвращаются как pandas DataFrame
Если DataFrame пустой → отправляем сообщение об отсутствии данных
Создаем два поднабора данных:
weight_data - строки, где есть данные о весе
nutrition_data - строки, где есть данные о питании
iloc[0] - самая свежая запись (первая строка после сортировки)
iloc[-1] - самая старая запись
Рассчитываем разницу
Форматируем ответ с использованием HTML-разметки (<b> для жирного текста)


nutrition.py:
Этот модуль представляет собой ядро функциональности фитнес-бота — обработку основных команд для трекинга питания и веса.
Модуль содержит 6 основных команд:
/nutrition - справочная информация
/track - добавление данных о питании
/weight - добавление веса
/today - просмотр сегодняшних данных
/calories - расчет нормы КБЖУ
/weekly_stats - статистика за неделю

@router.message(Command("nutrition"))
async def nutrition_command(message: types.Message):
Формирует структурированное HTML-сообщение
Показывает синтаксис всех команд с примерами
Использует <code> теги для форматирования команд
Служит "домашней страницей" функционала питания

. Команда /track - Трекинг питания
args = message.text.split()[1:]  # Разбиваем сообщение на части
Пример: /track 120 50 200 1800 → ['120', '50', '200', '1800']
protein = float(args[0])  # Белки (г)
fat = float(args[1])      # Жиры (г)
carbs = float(args[2])    # Углеводы (г)
calories = int(args[3])   # Калории (ккал)
сохранение в бд:
success = await db_manager.add_metric(
    user_id=user_id,
    protein=protein,
    fat=fat,
    carbs=carbs,
    calories=calories
)
Команда /weight - Трекинг веса
валидация диапазона веса
if weight < 30 or weight > 300:
    await message.answer("❌ Укажите реальный вес (30-300 кг)")
    return
success = await db_manager.add_metric(user_id=user_id, weight=weight)
Команда await в Python приостанавливает выполнение текущей асинхронной функции, пока не завершится другая асинхронная операция (корутина или задача), а затем возвращает её результат; 
Команда /today - Сегодняшние показатели
metrics = await db_manager.get_user_metrics_df(user_id, days=1)
Обработка DataFrame:
if metrics.empty:  # Проверка на пустой DataFrame
    await message.answer("📭 <b>Сегодня еще нет записей</b>...")
    return
today_data = metrics.iloc[0]  # Берем первую (последнюю) запись

if pd.notna(today_data['weight']):  # Проверяем, есть ли данные о весе
    response += f"<b>Вес:</b> {today_data['weight']} кг\n\n"

if pd.notna(today_data['calories']):  # Проверяем, есть ли данные о питании
    # Формируем секцию питания...
    Функция pd.notna() в библиотеке pandas проверяет данные (в Series или DataFrame) и возвращает булеву маску (True/False) для каждого элемента, указывая, является ли значение НЕ пропущенным. (пандас)
. Команда /calories - Расчет КБЖУ
user = await db_manager.get_user(user_id)
if not user:
    await message.answer("📋 <b>Сначала заполните анкету!</b>...")
    return
  Показывает нормы для конкретной цели пользователя
Дает практические рекомендации по командам
Ссылается на другие команды бота

Команда /weekly_stats - Недельная статистика
avg_calories = metrics['calories'].mean()  # Среднее по столбцу
avg_weight = metrics['weight'].mean()
weight_data = metrics[metrics['weight'].notna()]  # Фильтруем только записи с весом
if len(weight_data) >= 2:  # Нужно минимум 2 записи
    start_weight = weight_data.iloc[-1]['weight']  # Самая старая запись
    current_weight = weight_data.iloc[0]['weight']  # Самая новая запись
    change = current_weight - start_weight
    response += f"<b>Прогресс веса:</b> {change:+.1f} кг\n\n"


start.py:
Этот модуль — модуль онбординга и главного меню, который реализует систему заполнения анкеты, создание профиля пользователя и предоставляет основную навигацию по боту.
Состояния (FSM) - для управления процессом заполнения анкеты
Клавиатуры - для удобного взаимодействия с пользователем
Команды онбординга - процесс заполнения анкеты
Обработчики главного меню - навигация по функционалу бота
Система состояний (Finite State Machine - FSM)
FSM — это паттерн, который позволяет боту "помнить" на каком шаге диалога находится пользователь. Каждое состояние соответствует одному вопросу анкеты.
class Questionnaire(StatesGroup):
    age = State()
    weight = State()
    height = State()
    gender = State()
    activity_level = State()  # Изменено с activity на activity_level
    experience = State()
    goal = State()
Позволяет задавать вопросы по одному
Сохраняет промежуточные данные
Управляет последовательностью вопросов
Обрабатывает ответы контекстно

клава кока:
def get_main_keyboard():
    keyboard = [
        ["🏋️‍♂️ Тренировки", "🍎 Питание"],
        ["📊 Статистика", "👤 Профиль"],
        ["❓ Помощь"]
    ]
resize_keyboard=True - автоматически подстраивает размер кнопок
input_field_placeholder - подсказка в поле ввода
Постоянная клавиатура (не исчезает после нажатия)
get_gender_keyboard() - для выбора пола
get_activity_keyboard() - для уровня активности
get_experience_keyboard() - для уровня подготовки
get_goal_keyboard() - для выбора цели
Особенность: one_time_keyboard=True - клавиатура скрывается после выбораz

. Команды старта и помощи
@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer("🏋️‍♂️ <b>Добро пожаловать в Фитнес-Бот!</b>...")
    await state.clear()  # Очищаем состояние на случай прерванного диалога
Важно: state.clear() сбрасывает все состояния пользователя.
/help:
@router.message(Command("help"))
async def cmd_help(message: types.Message):

4. Процесс онбординга (Заполнение анкеты)
@router.message(Command("questionnaire"))
async def start_questionnaire(message: types.Message, state: FSMContext):
    await state.set_state(Questionnaire.age)
Устанавливает первое состояние (age) и убирает клавиатуру (ReplyKeyboardRemove()).
@router.message(Questionnaire.age)
async def process_age(message: types.Message, state: FSMContext):
message.text.strip().split()[0] - берёт только первое слово из сообщения
Валидация: 10 <= age <= 100
await state.update_data(age=age) - сохраняет возраст во временное хранилище
await state.set_state(Questionnaire.weight) - переходит к следующему состоянию
Шаг 3: Обработка веса
Аналогично возрасту, но:

Использует float() вместо int()

Валидация: 30 <= weight <= 300 (защита от нереальных значений)

Шаг 4: Обработка роста
Использует float() для роста

Валидация: 100 <= height <= 250

Шаг 5: Обработка пола
@router.message(Questionnaire.gender)
async def process_gender(message: types.Message, state: FSMContext):
    text = message.text.strip()
    if text not in ["👨 Мужчина", "👩 Женщина"]:
        await message.answer("❌ Пожалуйста, выберите пол используя кнопки:")
        return
    gender = "мужчина" if "Мужчина" in text else "женщина"
Особенность: Проверяет текст на соответствие кнопкам, а не произвольный ввод.

Шаг 6: Обработка активности
activity_map = {
    "🛋️ Низкая": "низкая",
    "🏃‍♂️ Средняя": "средняя",
    "💪 Высокая": "высокая",
    "🔥 Очень высокая": "очень высокая"
}
activity = activity_map[text]  # Преобразуем текст кнопки в значение
Особенность: Использует маппинг для преобразования текста кнопок в значения для БД.

Шаг 7: Обработка опыта
Аналогично активности, с собственным маппингом:

python
experience_map = {
    "🎯 Начинающий": "начинающий",
    "⚡ Средний": "средний",
    "🏆 Опытный": "опытный"
}
Шаг 8: Обработка цели и сохранение
@router.message(Questionnaire.goal)
async def process_goal(message: types.Message, state: FSMContext):
Проверка данных:
required_fields = ['age', 'weight', 'height', 'gender', 'activity_level', 'experience']
for field in required_fields:
    if field not in data:
        await message.answer("❌ Ошибка: отсутствуют данные...")
        await state.clear()
        return
Проверяет, что все обязательные поля собраны.

Сохранение в БД:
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
Сохраняет все собранные данные + информацию из Telegram профиля.

Расчет КБЖУ:
kbju = calculate_kbj(
    weight=data['weight'],
    height=data['height'],
    age=data['age'],
    gender=data['gender'],
    activity_level=data['activity_level'],
    goal=goal
)
Вызывает калькулятор для получения индивидуальных норм питания.

Завершение:
await state.clear()  # Очищаем состояние после успешного завершения
5. Обработчики кнопок главного меню
@router.message(lambda message: message.text == "🏋️‍♂️ Тренировки")
async def handle_training_button(message: types.Message):
Особенность: Использует lambda для фильтрации сообщений с определенным текстом.

Каждая кнопка:
Тренировки - описывает функционал тренировок и команду /get_plan
Питание - перечисляет все команды для трекинга питания
Статистика - показывает команды для аналитики
Профиль - ссылается на /profile и /questionnaire
Помощь - просто вызывает команду /help

6. Команда /profile
@router.message(Command("profile"))
async def cmd_profile(message: types.Message):
Логика работы:
Получение данных: user = await db_manager.get_user(message.from_user.id)
Проверка наличия анкеты: если нет → предложение заполнить
Расчет КБЖУ: на основе данных профиля

Формирование ответа: структурированное отображение всех данных
Особенность:
Использует значения по умолчанию в случае отсутствия данных:

user.get('weight', 70)  # Если weight нет в user, вернет 70
7. Тестовая команда /test_all
@router.message(Command("test_all"))
async def test_all_commands(message: types.Message):
Назначение: Для разработки и отладки. Показывает какие роутеры подключены и их команды.

8. Обработчик неизвестных сообщений (закомментирован)
#@router.message()
#async def handle_unknown_message(message: types.Message):
Закомментирован, так как может конфликтовать с другими обработчиками. Если раскомментировать — будет перехватывать ВСЕ сообщения, не обработанные другими хендлерами.


training.py:
Этот модуль — генератор индивидуальных тренировочных программ, который использует AI для создания персонализированных планов тренировок. 
from services.ai_client import AIClient
import logging

try:
    ai_client = AIClient()
    logger.info("AI клиент инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации AI клиента: {e}")
    ai_client = None

В Python try используется в конструкции try...except для определения блока кода, который может вызвать ошибку (исключение). Если в блоке try возникает исключение, выполнение этого блока немедленно прерывается, и программа ищет соответствующий блок except для обработки ошибки вместо аварийного завершения. 
AI клиент — абстракция над внешним AI сервисом (например, OpenAI GPT)
Graceful degradation — если AI недоступен, модуль продолжает работать с ограниченным функционалом (знвчения по умолчанию)
Логирование — запись состояния инициализации для диагностики

система состояний:
class TrainingOptions(StatesGroup):
    waiting_for_location = State()  # Шаг 1: Место тренировок
    waiting_for_days = State()      # Шаг 2: Дни тренировок
Основная команда /get_plan
user = await db_manager.get_user(message.from_user.id)
if not user:
    await message.answer("📋 Сначала заполните анкету...")
    return
обязательное заполнение анкеты
if ai_client is None:
    await message.answer("❌ Сейчас генератор тренировок временно недоступен...")
    return
если ai api не работает
keyboard = types.ReplyKeyboardMarkup(
    keyboard=[
        [types.KeyboardButton(text="🏠 Дома")],
        [types.KeyboardButton(text="🏋️‍♂️ Зал")],
        [types.KeyboardButton(text="🏃‍♂️ Улица")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True  # <-- Исчезает после выбора
)
await state.set_state(TrainingOptions.waiting_for_location)
Переход к ожиданию ответа о месте тренировок
@router.message(TrainingOptions.waiting_for_location)
async def process_training_location(message: types.Message, state: FSMContext):
валидация ввода:
location = message.text.strip()
valid_locations = ["🏠 Дома", "🏋️‍♂️ Зал", "🏃‍♂️ Улица"]
if location not in valid_locations:
    await message.answer("❌ Пожалуйста, выберите один из предложенных вариантов:")
    return
сохранение данных await state.update_data(location=location)

Запрос дней тренировок:
keyboard = types.ReplyKeyboardMarkup(
    keyboard=[
        [types.KeyboardButton(text="Пн, Ср, Пт")],
        [types.KeyboardButton(text="Вт, Чт, Сб")],
        [types.KeyboardButton(text="Пн, Вт, Ср, Чт, Пт")],
        [types.KeyboardButton(text="Индивидуально")]  # Для кастомного выбора
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)
Шаг 1: Получение всех данных
python
user_data = await state.get_data()
location = user_data.get('location', '🏋️‍♂️ Зал')  # Значение по умолчанию

# Двойная проверка пользователя
user = await db_manager.get_user(message.from_user.id)
if not user:
    await message.answer("❌ Ошибка: данные пользователя не найдены...")
    await state.clear()
    return

дальше идет наш промпт:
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
"""

Генерация через AI
training_plan = await ai_client.generate_training_plan(prompt)

удаляем времеенное сообщение после генерации тренировки
try:
    await wait_msg.delete()
except:
    pass  # Игнорируем ошибку если сообщение уже удалено
выводим результат:
await message.answer(
    f"✅ <b>Ваш индивидуальный план тренировок готов!</b>\n\n"
    f"<b>📍 Место:</b> {location}\n"
    f"<b>📅 Дни:</b> {training_days}\n\n"
    f"{training_plan[:3500]}\n\n"  # Ограничиваем длину для Telegram
    f"💪 <b>Начинайте тренироваться!</b>"
)
training_plan[:3500] — обрезает текст до 3500 символов (лимит Telegram)
HTML разметка для лучшего форматирования
Подтверждение успешной генерации
Глобальная обработка ошибок AI:
except Exception as e:
    logger.error(f"Ошибка генерации плана: {e}", exc_info=True)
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
  await state.clear()  # Всегда очищаем состояние в конце

  /training_info — справочная информация
@router.message(Command("training_info"))
async def training_info_command(message: types.Message):
Предоставляет:
Список команд
Объяснение процесса
Что включает в себя план
/test_training — диагностическая команда
python
@router.message(Command("test_training"))
async def test_training_command(message: types.Message):

  bot.py
  Это главный файл запуска бота — точка входа в приложение. Находится в корне проекта и обращается ко всем файлам

   Импорты и настройка логирования

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import BOT_TOKEN

from handlers.start import router as start_router
from handlers.analytics import router as analytics_router
from handlers.nutrition import router as nutrition_router
from handlers.training import router as training_router
asyncio — для асинхронного выполнения
aiogram — фреймворк для Telegram ботов
config — файл с конфигурацией (токен бота)
handlers — импорт всех роутеров (модулей обработки)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
%(asctime)s — временная метка
%(name)s — имя логгера (название модуля)
%(levelname)s — уровень (INFO, ERROR, WARNING)
%(message)s — сообщение

Основная функция main()
Шаг 1: Приветствие и проверка
print("=" * 50)
print("🤖 ЗАПУСК FITNESS BOT")
print("=" * 50)
Шаг 2: Диагностика импортов
print("🔍 Проверка импортов роутеров:")
print(f"  start_router: {'✅' if start_router else '❌'}")
print(f"  nutrition_router: {'✅' if nutrition_router else '❌'}")
print(f"  training_router: {'✅' if training_router else '❌'}")
print(f"  analytics_router: {'✅' if analytics_router else '❌'}")
Шаг 3: Проверка токена
if not BOT_TOKEN:
    print("❌ ОШИБКА: BOT_TOKEN не найден!")
    return
Критическая проверка — без токена бот не запустится.
print(f"✅ BOT_TOKEN найден: {BOT_TOKEN[:10]}...")
Показывает только первые 10 символов токена (безопасность).
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
Параметры:
token=BOT_TOKEN — токен для аутентификации в Telegram API
parse_mode=ParseMode.HTML — позволяет использовать HTML-разметку в сообщениях
Зачем HTML? Для красивого форматирования:
<b>жирный текст</b>
<i>курсив</i>
<code>моноширинный</code>
<a href="...">ссылка</a>
Диспетчер:
dp = Dispatcher()
Dispatcher — центральный объект aiogram, который:
Маршрутизирует сообщения к обработчикам
Управляет состояниями (FSM)
Обрабатывает middleware
Регистрирует роутеры

6. Запуск бота
Шаг 1: Очистка вебхуков
await bot.delete_webhook(drop_pending_updates=True)
Что делает:

Удаляет установленный вебхук (если был)
drop_pending_updates=True — игнорирует сообщения, пришедшие пока бот был офлайн
Зачем нужно:
Предотвращает обработку старых сообщений
Очищает очередь обновлений
Особенно важно при перезапуске бота
await dp.start_polling(bot)
Polling (long-polling) механизм:
while True:
    1. Запрос к Telegram API: "Есть новые сообщения?"
    2. Если есть — обработка
    3. Если нет — ожидание 1-2 секунды → повтор


SERVICES:
Конфигурация и инициализация
python
import aiohttp
import json
import logging
from config import AI_API_KEY, AI_API_URL, AI_MODEL, TRAINING_PROMPTS
logger = logging.getLogger(__name__)
class AIClient:
    def __init__(self):
        self.api_url = AI_API_URL
        self.api_key = AI_API_KEY
        self.model = AI_MODEL
        if not self.api_key:
            logger.warning("AI_API_KEY не настроен. AI функции будут недоступны.")
AI_API_KEY — API ключ для доступа к AI сервису
AI_API_URL — эндпоинт API (например, https://api.openai.com/v1/chat/completions)
AI_MODEL — модель AI (например, gpt-3.5-turbo или gpt-4)
TRAINING_PROMPTS — шаблоны промптов
Основной метод: generate_training_plan()
Архитектура запроса к AI API:

payload = {
    "model": self.model,
    "messages": [
       {
            "role": "system",
            "content": """Ты эксперт по фитнесу..."""
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    "max_tokens": 2000,
    "temperature": 0.7
}

User message (сообщение пользователя):
{
    "role": "user",
    "content": prompt
}
Передаёт промпт, сформированный в training_router.
headers = {
    "Authorization": f"Bearer {self.api_key}",
    "Content-Type": "application/json"
}

. HTTP клиент с aiohttp
python
async with aiohttp.ClientSession(
    connector=aiohttp.TCPConnector(ssl=False)  # ИСПРАВЛЕНО для MacOS
) as session:
Особенности реализации:
Асинхронный клиент (aiohttp) — не блокирует поток выполнения
Отключен SSL (ssl=False) — временное решение для проблем на MacOS
ВНИМАНИЕ: Для продакшена нужно использовать ssl=True или настроить сертификаты
Таймаут 30 секунд — защита от зависания запроса
обработка ответа
async with session.post(self.api_url, json=payload, headers=headers, timeout=30) as response:
    if response.status == 200:
        data = await response.json()
        content = data['choices'][0]['message']['content']
        logger.info(f"AI ответ получен, длина: {len(content)} символов")
        return content
Обработка ошибок:

except aiohttp.ClientError as e:
    logger.error(f"Ошибка подключения к AI API: {e}")
    return self._get_fallback_training_plan()
except Exception as e:
    logger.error(f"Непредвиденная ошибка в AI клиенте: {e}")
    return self._get_fallback_training_plan()
Метод _get_fallback_training_plan():
def _get_fallback_training_plan(self) -> str:
    """Запасной вариант плана тренировок (если AI не доступен)"""
    return """
🏋️‍♂️ *БАЗОВЫЙ ПЛАН ТРЕНИРОВОК*
...
"""
 Дополнительный метод: generate_nutrition_advice()
python
async def generate_nutrition_advice(self, user_data: dict) -> str:

промпт:
prompt = f"""
Пользователь фитнес-бота запросил рекомендации по питанию.

Данные пользователя:
- Цель: {user_data.get('goal', 'поддержание')}
- Вес: {user_data.get('weight', 70)} кг
...
"""
Умные fallback-рекомендации по питанию
def _get_fallback_nutrition_advice(self, user_data: dict) -> str:
    goal = user_data.get('goal', 'поддержание')
    
    if goal == 'похудение':
        return """
🥗 *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ ПОХУДЕНИЯ*
...
"""
    elif goal == 'набор массы':
        return """
💪 *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ НАБОРА МАССЫ*
...
"""
    else:
        return """
⚖️ *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ ПОДДЕРЖАНИЯ*
...
"""



calculator.py
Это модуль калькулятора фитнес-метрик — математическое ядро бота, которое рассчитывает все физиологические показатели. 
Модуль содержит 6 чистых функций (pure functions) для расчёта:

BMR — базовый метаболизм
TDEE — суточный расход калорий
КБЖУ — калории, белки, жиры, углеводы
BMI — индекс массы тела
Категория BMI — интерпретация индекса
Потребление воды — норма жидкости

 Базовая метаболическая формула
Функция calculate_bmr()
def calculate_bmr(weight: float, height: float, age: int, gender: str) -> float:

Суточный расход калорий
Функция calculate_tdee()
def calculate_tdee(bmr: float, activity_level: str) -> float:
коэффиценты активности которые умножаются на расход калорий базового метаболизма
activity_multipliers = {
    'низкая': 1.2,        # Сидячий образ жизни, офисная работа
    'средняя': 1.55,      # Тренировки 3-5 раз в неделю
    'высокая': 1.725,     # Ежедневные тренировки
    'очень высокая': 1.9  # Профессиональные спортсмены
}

Основная функция расчёта КБЖУ
Функция calculate_kbj()
def calculate_kbj(weight: float, height: float, age: int, gender: str,
                  activity_level: str, goal: str) -> dict:
валидация :
if weight <= 0 or height <= 0 or age <= 0:
    raise ValueError("Некорректные данные пользователя")

    goal_multipliers = {
    'похудение': 0.85,    # Дефицит 15% от TDEE
    'поддержание': 1.0,   # 100% TDEE
    'набор массы': 1.15   # Профицит 15% от TDEE
}
15% дефицит — безопасная скорость похудения (~0.5 кг в неделю)
15% профицит — оптимальный набор мышечной массы без лишнего жира
расчет белка:

if goal.lower() == 'похудение':
    protein = weight * 2.2      # Больше белка для сохранения мышц
elif goal.lower() == 'набор массы':
    protein = weight * 1.8      # Для роста мышц
else:
по такому же принципу расчет жиров углеводов и тд

Математика баланса:
Общие калории = калории_белков + калории_жиров + калории_углеводов
    protein = weight * 1.6      # Стандартная норма

. Индекс массы тела (имт)
Функция calculate_bmi()
def calculate_bmi(weight: float, height: float) -> float:
    height_m = height / 100  # Конвертация см → м
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)
def get_bmi_category(bmi: float) -> str:
    if bmi < 18.5:
        return "Недостаточный вес"
    elif 18.5 <= bmi < 25:
        return "Нормальный вес"
    elif 25 <= bmi < 30:
        return "Избыточный вес"
    else:
        return "Ожирение"

database.py:

Этот модуль — менеджер базы данных, который реализует весь CRUD-функционал приложения. 
1. Инициализация и подключение
Конструктор класса
class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path:
            self.db_path = db_path
        elif "sqlite:///" in DATABASE_URL:
            self.db_path = DATABASE_URL.replace("sqlite:///", "")
        else:
            self.db_path = "fitness_bot.db"

        self._init_db()

Прямой путь — если передан db_path
Из конфига — из DATABASE_URL типа sqlite:///fitness_bot.db
По умолчанию — fitness_bot.db в текущей директории

os.makedirs("data", exist_ok=True)
Создаёт папку data, если её нет
exist_ok=True — не выбрасывает ошибку, если папка уже существует

дальше идет сама база данных:
user_id как PRIMARY KEY (уникальный идентификатор Telegram)
Все поля могут быть NULL (пользователь может заполнять постепенно)
created_at автоматически заполняется текущим временем

Таблица 2: user_metrics — ежедневные метрики
date типа DATE (формат YYYY-MM-DD)
Один пользователь может иметь только одну запись в день (удаление старой)
Внешний ключ гарантирует целостность данных
Таблица 3: workout_logs — журнал тренировок
Таблица 4: training_plans — планы тренировок
Метод add_user() — добавление/обновление
Шаг 3: Проверка результата UPDATE
if cursor.rowcount > 0:
    conn.commit()
    conn.close()
    logger.info(f"Пользователь {user_id} обновлен")
    return True
Шаг 4: INSERT если пользователь новый
placeholders = ', '.join(['?' for _ in values])
field_names = ', '.join(fields)
insert_sql = f"INSERT OR IGNORE INTO users ({field_names}) VALUES ({placeholders})"
cursor.execute(insert_sql, values)
INSERT OR IGNORE — если пользователь уже существует, игнорирует вставку
Полезно для защиты от дубликатов
Метод get_user() — получение пользователя
async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
    conn.row_factory = sqlite3.Row  # ВАЖНО: возвращает словарь
    return dict(row) if row else None
все дальше я устал
