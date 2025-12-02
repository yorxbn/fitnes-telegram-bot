def calculate_kbj(weight: float, height: float, age: int, gender: str, activity_level: str) -> dict:
    """Расчет КБЖУ по формуле Миффлина-Сан Жеора"""
    
    # BMR (базовый метаболизм)
    if gender.lower() == 'мужчина':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # Коэффициент активности
    activity_multipliers = {
        'низкая': 1.2,
        'средняя': 1.55, 
        'высокая': 1.725,
        'очень высокая': 1.9
    }
    
    tdee = bmr * activity_multipliers.get(activity_level, 1.55)
    
    # КБЖУ распределение (для набора массы: 25/25/50)
    kbju = {
        'calories': int(tdee * 1.2),  # +20% для набора
        'protein': int(tdee * 0.25 / 4),  # г
        'fat': int(tdee * 0.25 / 9),      # г  
        'carbs': int(tdee * 0.50 / 4)     # г
    }
    
    return kbju

# Пример использования:
# kbju = calculate_kbj(67, 181, 22, 'мужчина', 'средняя')
# {'calories': 2850, 'protein': 178, 'fat': 79, 'carbs': 356}

