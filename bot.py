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

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


async def main():
    print("=" * 50)
    print("🤖 ЗАПУСК FITNESS BOT")
    print("=" * 50)

    # Проверяем импорты
    print("🔍 Проверка импортов роутеров:")
    print(f"  start_router: {'✅' if start_router else '❌'}")
    print(f"  nutrition_router: {'✅' if nutrition_router else '❌'}")
    print(f"  training_router: {'✅' if training_router else '❌'}")
    print(f"  analytics_router: {'✅' if analytics_router else '❌'}")

    if not BOT_TOKEN:
        print("❌ ОШИБКА: BOT_TOKEN не найден!")
        return

    print(f"✅ BOT_TOKEN найден: {BOT_TOKEN[:10]}...")

    # Создаем бота
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    # Создаем диспетчер
    dp = Dispatcher()

    # Подключаем все роутеры
    print("\n🔗 Регистрация роутеров:")

    try:
        dp.include_router(start_router)
        print("  ✅ start_router зарегистрирован")
    except Exception as e:
        print(f"  ❌ Ошибка регистрации start_router: {e}")

    try:
        dp.include_router(analytics_router)
        print("  ✅ analytics_router зарегистрирован")
    except Exception as e:
        print(f"  ❌ Ошибка регистрации analytics_router: {e}")

    try:
        dp.include_router(nutrition_router)
        print("  ✅ nutrition_router зарегистрирован")
    except Exception as e:
        print(f"  ❌ Ошибка регистрации nutrition_router: {e}")

    try:
        dp.include_router(training_router)
        print("  ✅ training_router зарегистрирован")
    except Exception as e:
        print(f"  ❌ Ошибка регистрации training_router: {e}")

    print(f"\n📊 Всего зарегистрировано роутеров: {len(dp.sub_routers)}")
    print("=" * 50)
    print("🚀 Бот запускается...")
    print("=" * 50)

    # Запускаем бота
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Бот остановлен")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")