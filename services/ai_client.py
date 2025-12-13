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

    async def generate_training_plan(self, prompt: str) -> str:
        """Генерация плана тренировок через AI API"""

        if not self.api_key:
            logger.warning("AI_API_KEY не настроен. Используется запасной план.")
            return self._get_fallback_training_plan()

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": """Ты эксперт по фитнесу и тренер. Создавай персонализированные планы тренировок.
                    Форматируй ответ для Telegram бота с использованием emoji и четкой структуры.
                    Используй только реальные упражнения, без выдуманных.
                    Не давай медицинских рекомендаций."""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 2000,
            "temperature": 0.7
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # ИСПРАВЛЕНО: Добавлен connector с ssl=False для MacOS
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
            try:
                async with session.post(self.api_url, json=payload, headers=headers, timeout=30) as response:
                    if response.status == 200:
                        data = await response.json()
                        content = data['choices'][0]['message']['content']
                        logger.info(f"AI ответ получен, длина: {len(content)} символов")
                        return content
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка AI API ({response.status}): {error_text}")
                        return self._get_fallback_training_plan()

            except aiohttp.ClientError as e:
                logger.error(f"Ошибка подключения к AI API: {e}")
                return self._get_fallback_training_plan()
            except Exception as e:
                logger.error(f"Непредвиденная ошибка в AI клиенте: {e}")
                return self._get_fallback_training_plan()

    async def generate_nutrition_advice(self, user_data: dict) -> str:
        """Генерация рекомендаций по питанию"""

        if not self.api_key:
            logger.warning("AI_API_KEY не настроен. Используются запасные рекомендации.")
            return self._get_fallback_nutrition_advice(user_data)

        prompt = f"""
        Пользователь фитнес-бота запросил рекомендации по питанию.

        Данные пользователя:
        - Цель: {user_data.get('goal', 'поддержание')}
        - Вес: {user_data.get('weight', 70)} кг
        - Рост: {user_data.get('height', 175)} см
        - Возраст: {user_data.get('age', 25)} лет
        - Пол: {user_data.get('gender', 'мужчина')}
        - Уровень активности: {user_data.get('activity_level', 'средняя')}
        - Рекомендуемые калории: {user_data.get('calories', 2500)} ккал/день
        - Рекомендуемые белки: {user_data.get('protein', 120)} г/день

        Создай краткие и практичные рекомендации по питанию для Telegram бота.
        Включи:
        1. Общие принципы питания для цели пользователя
        2. Примерный рацион на день
        3. Рекомендации по времени приема пищи
        4. Полезные продукты
        5. Чего следует избегать

        Формат: для Telegram (используй emoji, короткие абзацы)
        """

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Ты диетолог и эксперт по питанию. Давай практичные советы по питанию для фитнеса."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 1500,
            "temperature": 0.7
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # ИСПРАВЛЕНО: Добавлен connector с ssl=False
        async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=False)) as session:
            try:
                async with session.post(self.api_url, json=payload, headers=headers, timeout=30) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
                    else:
                        return self._get_fallback_nutrition_advice(user_data)

            except Exception:
                return self._get_fallback_nutrition_advice(user_data)

    def _get_fallback_training_plan(self) -> str:
        """Запасной вариант плана тренировок (если AI не доступен)"""
        return """
🏋️‍♂️ *БАЗОВЫЙ ПЛАН ТРЕНИРОВОК*

*Общие рекомендации:*
• Тренируйтесь 3-4 раза в неделю
• Отдых между тренировками не менее 48 часов
• Всегда делайте разминку 10-15 минут

*День 1: ВЕРХНЯЯ ЧАСТЬ ТЕЛА*
• Жим лежа: 4x8-12
• Тяга штанги в наклоне: 4x8-12
• Жим гантелей сидя: 3x10-15
• Подтягивания/Тяга верхнего блока: 3xдо отказа
• Отжимания на брусьях: 3x10-15

*День 2: НОГИ*
• Приседания со штангой: 4x8-12
• Становая тяга: 3x6-10
• Жим ногами: 3x10-15
• Выпады: 3x10-12 на каждую ногу
• Подъемы на носки: 4x15-20

*День 3: ФУЛЛБАДИ (все тело)*
• Становая тяга: 3x6-10
• Жим штанги стоя: 4x8-12
• Подтягивания: 3xдо отказа
• Жим лежа: 3x8-12
• Приседания: 3x8-12

*Советы:*
• Увеличивайте вес постепенно
• Следите за техникой
• Восстанавливайтесь (сон 7-8 часов)
• Пейте воду во время тренировки

💪 *Начинайте с легких весов и увеличивайте постепенно!*
"""

    def _get_fallback_nutrition_advice(self, user_data: dict) -> str:
        """Запасные рекомендации по питанию"""
        goal = user_data.get('goal', 'поддержание')

        if goal == 'похудение':
            return """
🥗 *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ ПОХУДЕНИЯ*

*Основные принципы:*
• Дефицит калорий 300-500 ккал от нормы
• Белок: 1.8-2.2 г на кг веса
• Жиры: 0.8-1 г на кг веса
• Углеводы: остаток калорий

*Примерный рацион:*
🥞 *Завтрак:* Омлет из 3 яиц с овощами
🍗 *Обед:* Куриная грудка 200г + гречка 100г + овощи
🥛 *Перекус:* Творог 150г + ягоды
🐟 *Ужин:* Рыба на пару 200г + салат

*Рекомендации:*
• Ешьте каждые 3-4 часа
• Пейте 2-3 литра воды в день
• Исключите сладкие напитки и фастфуд
• Ужинайте за 2-3 часа до сна
        """
        elif goal == 'набор массы':
            return """
💪 *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ НАБОРА МАССЫ*

*Основные принципы:*
• Профицит калорий 300-500 ккал от нормы
• Белок: 1.6-2 г на кг веса
• Углеводы: 4-6 г на кг веса
• Жиры: 1-1.5 г на кг веса

*Примерный рацион:*
🍌 *Завтрак:* Овсянка 100г + яйца 3 шт + фрукты
🍚 *Обед:* Говядина 200г + рис 150г + овощи
🥜 *Перекус:* Протеиновый коктейль + орехи
🍠 *Ужин:* Курица 200г + картофель 150г + салат
🥛 *Перед сном:* Творог 200г

*Рекомендации:*
• Ешьте 5-6 раз в день
• Пейте много воды
• Углеводы после тренировки
• Не пропускайте приемы пищи
        """
        else:
            return """
⚖️ *РЕКОМЕНДАЦИИ ПО ПИТАНИЮ ДЛЯ ПОДДЕРЖАНИЯ*

*Основные принципы:*
• Поддерживающий уровень калорий
• Белок: 1.4-1.8 г на кг веса
• Сбалансированное соотношение БЖУ

*Примерный рацион:*
🥣 *Завтрак:* Творог 150г + цельнозерновой хлеб
🥗 *Обед:* Индейка 150г + гречка 100г + овощи
🍎 *Перекус:* Фрукты + йогурт
🐠 *Ужин:* Лосось 150г + овощи на пару

*Рекомендации:*
• Ешьте разнообразную пищу
• Следите за качеством продуктов
• Пейте достаточное количество воды
• Избегайте переедания вечером
        """