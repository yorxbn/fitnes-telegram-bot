import sqlite3
import os

print("🎯 Начало выполнения test_database.py")

class DatabaseManager:
    def __init__(self, db_path="data/test.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        print("🔄 Шаг 1: Создание базы данных...")
        os.makedirs("data", exist_ok=True)
        print("✅ Шаг 2: Папка data создана")
        
        conn = sqlite3.connect(self.db_path)
        print("✅ Шаг 3: Подключение к БД установлено")
        
        cursor = conn.cursor()
        print("✅ Шаг 4: Курсор создан")

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                age INTEGER
            )
        ''')
        print("✅ Шаг 5: Таблица users создана")
        
        conn.commit()
        conn.close()
        print("✅ Шаг 6: База данных создана!")

if __name__ == "__main__":
    print("🚀 Запуск теста...")
    db = DatabaseManager()
    print("🎉 Тест завершен успешно!")