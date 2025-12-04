import os
import pandas as pd
from datetime import date
import logging
import aiosqlite
from typing import Optional, Dict, Any, List
from config import DATABASE_URL

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, db_path: str = None):
        if db_path:
            self.db_path = db_path
        elif "sqlite:///" in DATABASE_URL:
            self.db_path = DATABASE_URL.replace("sqlite:///", "")
        else:
            self.db_path = "data/fitness_bot.db"
        
        self._init_sync_db()
    
    def _init_sync_db(self):
        import sqlite3
        
        os.makedirs(os.path.dirname(self.db_path) if "/" in self.db_path else "data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                age INTEGER,
                weight REAL,
                height REAL,
                gender TEXT DEFAULT 'мужчина',
                activity_level TEXT DEFAULT 'средняя',
                experience TEXT DEFAULT 'начинающий',
                goal TEXT,
                training_days TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )  
        ''')
        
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                plan_text TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    async def _get_connection(self) -> aiosqlite.Connection:
        return await aiosqlite.connect(self.db_path)
    
    async def add_user(
        self, 
        user_id: int, 
        age: Optional[int] = None,
        weight: Optional[float] = None,
        height: Optional[float] = None,
        gender: Optional[str] = None,
        activity_level: Optional[str] = None,
        experience: Optional[str] = None,
        goal: Optional[str] = None,
        training_days: Optional[str] = None,
        location: Optional[str] = None,
        username: Optional[str] = None,
        full_name: Optional[str] = None
    ) -> bool:
        async with await self._get_connection() as conn:
            await conn.execute('''
                INSERT OR REPLACE INTO users 
                (user_id, username, full_name, age, weight, height, gender, activity_level, experience, goal, training_days, location)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, username, full_name, age, weight, height, gender, activity_level, experience, goal, training_days, location))
            await conn.commit()
        
        logger.info(f"Пользователь {user_id} сохранен")
        return True
    
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        async with await self._get_connection() as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute('''
                SELECT * FROM users WHERE user_id = ?
            ''', (user_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None
    
    async def get_user_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        user = await self.get_user(user_id)
        if not user:
            return None
        
        return {
            'weight': user.get('weight', 70.0),
            'height': user.get('height', 175.0),
            'age': user.get('age', 25),
            'gender': user.get('gender', 'мужчина'),
            'activity_level': user.get('activity_level', 'средняя'),
            'experience': user.get('experience', 'начинающий'),
            'goal': user.get('goal', 'поддержание')
        }
    
    async def add_metric(
        self, 
        user_id: int, 
        weight: Optional[float] = None, 
        calories: Optional[int] = None, 
        protein: Optional[int] = None, 
        fat: Optional[int] = None, 
        carbs: Optional[int] = None
    ) -> bool:
        async with await self._get_connection() as conn:
            today = date.today().isoformat()
            await conn.execute('''
                INSERT OR REPLACE INTO user_metrics 
                (user_id, date, weight, calories, protein, fat, carbs)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, today, weight, calories, protein, fat, carbs))
            await conn.commit()
        
        logger.info(f"Метрики пользователя {user_id} сохранены")
        return True
    
    async def add_workout_log(
        self,
        user_id: int,
        workout_type: str,
        duration_minutes: int,
        completed: bool = True
    ) -> bool:
        async with await self._get_connection() as conn:
            today = date.today().isoformat()
            await conn.execute('''
                INSERT INTO workout_logs 
                (user_id, date, workout_type, completed, duration_minutes)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, today, workout_type, completed, duration_minutes))
            await conn.commit()
        
        logger.info(f"Тренировка пользователя {user_id} сохранена")
        return True
    
    async def save_training_plan(self, user_id: int, plan_text: str) -> bool:
        async with await self._get_connection() as conn:
            await conn.execute('''
                INSERT INTO training_plans (user_id, plan_text) VALUES (?, ?)
            ''', (user_id, plan_text))
            await conn.commit()
        
        logger.info(f"План тренировки пользователя {user_id} сохранен")
        return True
    
    async def get_latest_training_plan(self, user_id: int) -> Optional[str]:
        async with await self._get_connection() as conn:
            cursor = await conn.execute('''
                SELECT plan_text FROM training_plans 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT 1
            ''', (user_id,))
            row = await cursor.fetchone()
            return row[0] if row else None
    
    async def get_user_metrics_df(self, user_id: int, days: int = 30) -> pd.DataFrame:
        async with await self._get_connection() as conn:
            query = """
                SELECT date, weight, calories, protein, fat, carbs
                FROM user_metrics 
                WHERE user_id = ? 
                AND date >= date('now', '-' || ? || ' days')
                ORDER BY date DESC
            """
            
            cursor = await conn.execute(query, (user_id, days))
            rows = await cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            
            df = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame(columns=columns)
        
        logger.info(f"Получено {len(df)} записей для пользователя {user_id}")
        return df
    
    async def get_user_workouts(self, user_id: int, days: int = 30) -> List[Dict[str, Any]]:
        async with await self._get_connection() as conn:
            conn.row_factory = aiosqlite.Row
            cursor = await conn.execute('''
                SELECT * FROM workout_logs 
                WHERE user_id = ? 
                AND date >= date('now', '-' || ? || ' days')
                ORDER BY date DESC
            ''', (user_id, days))
            
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
    
    async def get_user_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        async with await self._get_connection() as conn:
            conn.row_factory = aiosqlite.Row
            
            cursor = await conn.execute('''
                SELECT 
                    AVG(weight) as avg_weight,
                    AVG(calories) as avg_calories,
                    AVG(protein) as avg_protein,
                    AVG(fat) as avg_fat,
                    AVG(carbs) as avg_carbs,
                    COUNT(*) as total_days
                FROM user_metrics 
                WHERE user_id = ? 
                AND date >= date('now', '-' || ? || ' days')
            ''', (user_id, days))
            metrics_stats = await cursor.fetchone()
            
            cursor = await conn.execute('''
                SELECT 
                    COUNT(*) as total_workouts,
                    SUM(duration_minutes) as total_minutes,
                    AVG(duration_minutes) as avg_duration
                FROM workout_logs 
                WHERE user_id = ? 
                AND date >= date('now', '-' || ? || ' days')
            ''', (user_id, days))
            workouts_stats = await cursor.fetchone()
            
            return {
                'metrics': dict(metrics_stats) if metrics_stats else {},
                'workouts': dict(workouts_stats) if workouts_stats else {}
            }


db_manager = DatabaseManager()