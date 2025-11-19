import sqlite3
import pandas as pd
from datetime import datetime, date
import os
import logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path="data/fitness_bot.db"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        print("🔄 Создание базы данных...", flush=True)
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        #пацыки это таблица с пользователями и их данными
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                age INTEGER,
                weight REAL,
                height REAL,
                goal TEXT,
                training_days TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )  
        ''')
        # таблица с метриками пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date DATE,
                weight REAL,
                calories INTEGER,
                protein INTEGER,
                fat INTEGER,
                carbs INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                UNIQUE(user_id, date)
            )
        ''')

        #таблица с данными о тренировках    
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workout_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date DATE,
                workout_type TEXT,
                completed BOOLEAN DEFAULT 1,
                duration_minutes INTEGER,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        conn.commit()
        conn.close()
        print("База данных работает", flush=True)

    def add_user(self, user_id, age,weight,height,goal, training_days,location):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        #замена/добавление пользователя если уже существует
        cursor.execute('''
            INSERT OR REPLACE INTO users 
            (user_id, age, weight, height, goal, training_days, location)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, age, weight, height, goal, training_days, location))
        conn.commit()
        conn.close()
        logger.info(f"Пользователь {user_id} сохранен в базу")
        return True
    
    def add_metric(self, user_id, weight=None, calories=None, protein=None, fat=None, carbs=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = date.today().isoformat()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_metrics 
            (user_id, date, weight, calories, protein, fat, carbs)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, today, weight, calories, protein, fat, carbs))
        conn.commit()
        conn.close()
        logger.info(f"метрики юзера {user_id} сохранены в базу")
        return True
    
    def get_user_metrics(self, user_id, days=30):
        conn = sqlite3.connect(self.db_path)
        
        query = """
            SELECT date, weight, calories, protein, fat, carbs
            FROM user_metrics 
            WHERE user_id = ? 
            AND date >= date('now', '-' || ? || ' days')
            ORDER BY date DESC
        """
        
        df = pd.read_sql_query(query, conn, params=(user_id, days))
        conn.close()
        logger.info(f"Получено {len(df)} записей для пользователя {user_id}")
        return df
    
