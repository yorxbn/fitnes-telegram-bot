import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from config import BOT_TOKEN

# Импортируем роутеры
from handlers.start import router as start_router
from handlers.analytics import router as analytics_router
from handlers.nutrition import router as nutrition_router
from handlers.training import router as training_router

logging.basicConfig(level=logging.INFO)

async def test():
    print("🔍 ТЕСТ КОМАНД И РОУТЕРОВ")
    print("=" * 50)
    
    # Проверяем команды в каждом роутере
    routers = [
        ("start_router", start_router),
        ("nutrition_router", nutrition_router),
        ("training_router", training_router),
        ("analytics_router", analytics_router)
    ]
    
    for name, router in routers:
        print(f"\n📋 {name}:")
        if hasattr(router, 'message_handlers'):
            for handler in router.message_handlers.handlers:
                filters = handler.filters
                if hasattr(filters, 'commands'):
                    if isinstance(filters.commands, (list, tuple)):
                        for cmd in filters.commands:
                            print(f"  ✅ /{cmd}")
        else:
            print("  ❌ Нет обработчиков сообщений")

async def main():
    print("🤖 ЗАПУСК ТЕСТА БОТА")
    print("=" * 50)
    
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN не найден!")
        return
    
    print(f"✅ BOT_TOKEN: {BOT_TOKEN[:10]}...")
    
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    
    dp = Dispatcher()
    
    # Регистрируем роутеры
    dp.include_router(start_router)
    dp.include_router(nutrition_router)
    dp.include_router(training_router)
    dp.include_router(analytics_router)
    
    print(f"\n✅ Зарегистрировано роутеров: {len(dp.sub_routers)}")
    
    # Тестируем команды
    await test()
    
    # Проверяем доступные команды у бота
    print("\n🔍 ЗАПРОС КОМАНД У TELEGRAM API")
    print("=" * 50)
    try:
        commands = await bot.get_my_commands()
        if commands:
            for cmd in commands:
                print(f"  ✅ /{cmd.command} - {cmd.description}")
        else:
            print("  ⚠️ Команды не установлены у бота")
    except Exception as e:
        print(f"  ❌ Ошибка запроса команд: {e}")
    
    await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())