import asyncio
from services.database import db_manager

async def test_database():
    print("Тестирование базы данных")
    
    test_user_id = 99999
    
    await db_manager.add_user(
        user_id=test_user_id,
        age=30,
        weight=80.0,
        height=180.0,
        goal="поддержание",
        training_days="вт,чт",
        location="зал",
        username="test_user",
        full_name="Тестовый Пользователь"
    )
    print("Пользователь добавлен")
    
    await db_manager.add_metric(
        user_id=test_user_id,
        weight=79.5,
        calories=2200,
        protein=160,
        fat=60,
        carbs=270
    )
    print("Метрики добавлены")
    
    user = await db_manager.get_user(test_user_id)
    if user:
        print(f"Данные пользователя: {user}")
    
    metrics = await db_manager.get_user_metrics_df(test_user_id, days=7)
    print(f"Получено записей: {len(metrics)}")
    if not metrics.empty:
        print(metrics.head())
    
    await db_manager.add_workout_log(
        user_id=test_user_id,
        workout_type="Силовая тренировка",
        duration_minutes=60
    )
    print("Тренировка добавлена")
    
    workouts = await db_manager.get_user_workouts(test_user_id, days=7)
    print(f"Тренировок за 7 дней: {len(workouts)}")
    
    stats = await db_manager.get_user_stats(test_user_id, days=7)
    print(f"Статистика: {stats}")

async def main():
    try:
        await test_database()
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())