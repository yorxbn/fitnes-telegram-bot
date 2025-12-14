
import os
import sqlite3
import pandas as pd
from datetime import date
import logging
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
            self.db_path = "fitness_bot.db"

        self._init_db()

    def _init_db(self):
        """Инициализация базы данных (синхронно)"""
        os.makedirs("data", exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                age INTEGER,
                weight REAL,
                height REAL,
                gender TEXT,
                activity_level TEXT,
                experience TEXT,
                goal TEXT,
                training_days TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Таблица метрик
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
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')

        # Таблица тренировок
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

        # Таблица планов тренировок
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

    def _get_connection(self):
        """Получение соединения с базой данных"""
        return sqlite3.connect(self.db_path)

    async def add_user(self, user_id: int, **kwargs) -> bool:
        """Добавление/обновление пользователя (упрощенная версия)"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Собираем данные
            fields = ['user_id']
            values = [user_id]

            for key, value in kwargs.items():
                if value is not None:
                    fields.append(key)
                    values.append(value)

            # 1. Сначала пытаемся обновить существующего пользователя
            if len(fields) > 1:  # Есть поля кроме user_id
                set_parts = []
                update_values = []

                for i in range(1, len(fields)):
                    set_parts.append(f"{fields[i]} = ?")
                    update_values.append(values[i])

                update_values.append(user_id)  # Для WHERE
                set_clause = ', '.join(set_parts)

                update_sql = f"UPDATE users SET {set_clause} WHERE user_id = ?"
                cursor.execute(update_sql, update_values)

                # Проверяем, обновилась ли хоть одна строка
                if cursor.rowcount > 0:
                    conn.commit()
                    conn.close()
                    logger.info(f"Пользователь {user_id} обновлен")
                    return True

            # 2. Если пользователь не существует, вставляем нового
            placeholders = ', '.join(['?' for _ in values])
            field_names = ', '.join(fields)

            insert_sql = f"INSERT OR IGNORE INTO users ({field_names}) VALUES ({placeholders})"
            cursor.execute(insert_sql, values)

            conn.commit()
            conn.close()

            logger.info(f"Пользователь {user_id} сохранен/обновлен")
            return True

        except Exception as e:
            logger.error(f"Ошибка сохранения пользователя {user_id}: {e}")
            return False

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение пользователя"""
        try:
            conn = self._get_connection()
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
            row = cursor.fetchone()
            conn.close()

            return dict(row) if row else None

        except Exception as e:
            logger.error(f"Ошибка получения пользователя {user_id}: {e}")
            return None

    async def get_user_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение профиля пользователя"""
        user = await self.get_user(user_id)
        if not user:
            return None

        return {
            'weight': user.get('weight'),
            'height': user.get('height'),
            'age': user.get('age'),
            'gender': user.get('gender'),
            'activity_level': user.get('activity_level'),
            'experience': user.get('experience'),
            'goal': user.get('goal')
        }

    async def add_metric(self, user_id: int, **kwargs) -> bool:
        """Добавление метрик"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Удаляем старую запись за сегодня
            today = date.today().isoformat()
            cursor.execute('''
                DELETE FROM user_metrics 
                WHERE user_id = ? AND date = ?
            ''', (user_id, today))

            # Добавляем новые данные
            fields = ['user_id', 'date']
            values = [user_id, today]

            for key, value in kwargs.items():
                if value is not None:
                    fields.append(key)
                    values.append(value)

            placeholders = ', '.join(['?' for _ in values])
            field_names = ', '.join(fields)

            cursor.execute(f'''
                INSERT INTO user_metrics ({field_names}) 
                VALUES ({placeholders})
            ''', values)

            conn.commit()
            conn.close()

            logger.info(f"Метрики пользователя {user_id} сохранены")
            return True

        except Exception as e:
            logger.error(f"Ошибка сохранения метрик пользователя {user_id}: {e}")
            return False

    async def get_user_metrics_df(self, user_id: int, days: int = 30) -> pd.DataFrame:
        """Получение метрик в DataFrame"""
        try:
            conn = self._get_connection()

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

        except Exception as e:
            logger.error(f"Ошибка получения метрик пользователя {user_id}: {e}")
            return pd.DataFrame()

    async def get_user_stats(self, user_id: int, days: int = 30) -> Dict[str, Any]:
        """Получение статистики"""
        try:
            conn = self._get_connection()

            # Статистика по метрикам
            metrics_query = '''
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
            '''

            cursor = conn.cursor()
            cursor.execute(metrics_query, (user_id, days))
            metrics_row = cursor.fetchone()

            # Статистика по тренировкам
            workouts_query = '''
                SELECT 
                    COUNT(*) as total_workouts,
                    SUM(duration_minutes) as total_minutes,
                    AVG(duration_minutes) as avg_duration
                FROM workout_logs 
                WHERE user_id = ? 
                AND date >= date('now', '-' || ? || ' days')
            '''

            cursor.execute(workouts_query, (user_id, days))
            workouts_row = cursor.fetchone()

            conn.close()

            return {
                'metrics': {
                    'avg_weight': metrics_row[0] if metrics_row[0] else None,
                    'avg_calories': metrics_row[1] if metrics_row[1] else None,
                    'avg_protein': metrics_row[2] if metrics_row[2] else None,
                    'avg_fat': metrics_row[3] if metrics_row[3] else None,
                    'avg_carbs': metrics_row[4] if metrics_row[4] else None,
                    'total_days': metrics_row[5] if metrics_row[5] else 0
                },
                'workouts': {
                    'total_workouts': workouts_row[0] if workouts_row[0] else 0,
                    'total_minutes': workouts_row[1] if workouts_row[1] else 0,
                    'avg_duration': workouts_row[2] if workouts_row[2] else 0
                }
            }

        except Exception as e:
            logger.error(f"Ошибка получения статистики пользователя {user_id}: {e}")
            return {'metrics': {}, 'workouts': {}}


db_manager = DatabaseManager()