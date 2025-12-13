import os
import sys

print("=" * 50)
print("📁 ПРОВЕРКА СТРУКТУРЫ ПРОЕКТА")
print("=" * 50)

# Проверяем текущую директорию
print(f"📂 Текущая директория: {os.getcwd()}")
print()

# Проверяем файлы
files_to_check = [
    'bot.py',
    'config.py',
    'handlers/__init__.py',
    'handlers/start.py',
    'handlers/nutrition.py',
    'handlers/analytics.py',
    'handlers/training.py',
    'services/__init__.py',
    'services/database.py',
    'services/calculator.py',
    'services/ai_client.py',
    'services/excel_generator.py',
    '.env'
]

for file in files_to_check:
    if os.path.exists(file):
        print(f"✅ {file}")
    else:
        print(f"❌ {file} - ОТСУТСТВУЕТ")

print()
print("=" * 50)
print("🔍 ПРОВЕРКА ИМПОРТОВ")
print("=" * 50)

# Проверяем импорты
test_imports = """
try:
    from config import BOT_TOKEN
    print("✅ config.py")
except Exception as e:
    print(f"❌ config.py: {e}")

try:
    from handlers.start import router as start_router
    print("✅ handlers.start")
except Exception as e:
    print(f"❌ handlers.start: {e}")

try:
    from handlers.nutrition import router as nutrition_router
    print("✅ handlers.nutrition")
except Exception as e:
    print(f"❌ handlers.nutrition: {e}")

try:
    from handlers.analytics import router as analytics_router
    print("✅ handlers.analytics")
except Exception as e:
    print(f"❌ handlers.analytics: {e}")

try:
    from handlers.training import router as training_router
    print("✅ handlers.training")
except Exception as e:
    print(f"❌ handlers.training: {e}")

try:
    from services.database import db_manager
    print("✅ services.database")
except Exception as e:
    print(f"❌ services.database: {e}")

try:
    from services.calculator import calculate_kbj
    print("✅ services.calculator")
except Exception as e:
    print(f"❌ services.calculator: {e}")
"""

exec(test_imports)

print()
print("=" * 50)
print("🚀 Запуск проверки завершен")
print("=" * 50)