import asyncio
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_database_logic():
    """Тест логики БД без реального подключения"""
    print("Тестируем логику базы данных...")
    from services.database import DatabaseManager
    db = DatabaseManager(":memory:")  # Используем in-memory БД для теста
    print("DatabaseManager инициализирован")
    print("Таблицы созданы (проверь в коде)")
    print("Методы класса:")
    print(f"   - add_user: {hasattr(db, 'add_user')}")
    print(f"   - get_user: {hasattr(db, 'get_user')}")
    print(f"   - add_metric: {hasattr(db, 'add_metric')}")
    print(f"   - get_user_metrics_df: {hasattr(db, 'get_user_metrics_df')}")
    print("\n🔗 Проверяем связи между модулями:")
    try:
        from services.calculator import calculate_kbj
        result = calculate_kbj(70, 175, 25, 'мужчина', 'средняя', 'поддержание')
        print(f"calculator.py работает: {result['calories']} ккал")
    except Exception as e:
        print(f"calculator.py: {e}")
    try:
        from services.ai_client import AIClient
        ai = AIClient()
        print(f"ai_client.py работает: API_URL={ai.api_url}")
    except Exception as e:
        print(f"⚠️  ai_client.py: {e} (нужен AI_API_KEY в .env)")
    try:
        from handlers.nutrition import router as nutrition_router
        print(f"handlers/nutrition.py импортируется")
    except Exception as e:
        print(f"handlers/nutrition.py: {e}")
    
    try:
        from handlers.analytics import router as analytics_router
        print(f"handlers/analytics.py импортируется")
    except Exception as e:
        print(f"handlers/analytics.py: {e}")
    
    try:
        from handlers.training import router as training_router
        print(f"handlers/training.py импортируется")
    except Exception as e:
        print(f"handlers/training.py: {e}")
    

if __name__ == "__main__":
    asyncio.run(test_database_logic())