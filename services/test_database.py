# test_database.py
from database import DatabaseManager

def main():
    print("Тестирование базы данных")
    
    db = DatabaseManager()
    
    # Тестовые данные
    test_user_id = 99999
    db.add_user(
        user_id=test_user_id,
        age=30,
        weight=80.0,
        height=180.0,
        goal="поддержание",
        training_days="вт,чт",
        location="зал"
    )
    print("Пользователь добавлен")
    db.add_metric(
        user_id=test_user_id,
        weight=79.5,
        calories=2200,
        protein=160,
        fat=60,
        carbs=270
    )
    print("Метрики добавлены")
    metrics = db.get_user_metrics(test_user_id)
    print(f" Получено записей: {len(metrics)}")
    print(metrics.head())
    

if __name__ == "__main__":
    main()