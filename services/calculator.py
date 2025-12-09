def calculate_bmr(weight: float, height: float, age: int, gender: str) -> float:
    """
    Рассчитывает базовый метаболизм (BMR) по формуле Миффлина-Сан Жеора

    weight: вес в кг
    height: рост в см
    age: возраст в годах
    gender: 'мужчина' или 'женщина'
    """
    if gender.lower() == 'мужчина':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    return bmr


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Рассчитывает суточный расход калорий (TDEE) на основе уровня активности
    """
    activity_multipliers = {
        'низкая': 1.2,
        'средняя': 1.55,
        'высокая': 1.725,
        'очень высокая': 1.9
    }

    multiplier = activity_multipliers.get(activity_level.lower(), 1.55)
    return bmr * multiplier


def calculate_kbj(weight: float, height: float, age: int, gender: str,
                  activity_level: str, goal: str) -> dict:
    """
    Основная функция для расчета КБЖУ
    """
    # Проверяем входные данные
    if weight <= 0 or height <= 0 or age <= 0:
        raise ValueError("Некорректные данные пользователя")

    # Рассчитываем BMR и TDEE
    bmr = calculate_bmr(weight, height, age, gender)
    tdee = calculate_tdee(bmr, activity_level)

    # Корректируем калории в зависимости от цели
    goal_multipliers = {
        'похудение': 0.85,  # дефицит 15%
        'поддержание': 1.0,
        'набор массы': 1.15  # профицит 15%
    }

    multiplier = goal_multipliers.get(goal.lower(), 1.0)
    calories = tdee * multiplier

    # Рассчитываем белки
    if goal.lower() == 'похудение':
        protein = weight * 2.2  # Больше белка при похудении
    elif goal.lower() == 'набор массы':
        protein = weight * 1.8  # Белок для роста мышц
    else:
        protein = weight * 1.6  # Стандартная норма

    # Рассчитываем жиры (25-30% от калорий)
    fat_calories = calories * 0.25
    fat = fat_calories / 9  # 1г жира = 9 ккал

    # Рассчитываем углеводы (остаток)
    protein_calories = protein * 4
    remaining_calories = calories - protein_calories - fat_calories

    if remaining_calories < 0:
        remaining_calories = 0

    carbs = remaining_calories / 4  # 1г углеводов = 4 ккал

    # Округляем значения
    return {
        'calories': round(calories),
        'protein': round(protein),
        'fat': round(fat),
        'carbs': round(carbs)
    }


def calculate_bmi(weight: float, height: float) -> float:
    """Рассчитывает индекс массы тела (BMI)"""
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 1)


def get_bmi_category(bmi: float) -> str:
    """Определяет категорию по BMI"""
    if bmi < 18.5:
        return "Недостаточный вес"
    elif 18.5 <= bmi < 25:
        return "Нормальный вес"
    elif 25 <= bmi < 30:
        return "Избыточный вес"
    else:
        return "Ожирение"


def calculate_water_intake(weight: float, activity_level: str) -> float:
    """
    Рассчитывает рекомендуемое потребление воды
    weight: вес в кг
    activity_level: уровень активности
    """
    base_water = weight * 30  # 30 мл на кг веса

    activity_multipliers = {
        'низкая': 1.0,
        'средняя': 1.2,
        'высокая': 1.5,
        'очень высокая': 1.8
    }

    multiplier = activity_multipliers.get(activity_level.lower(), 1.0)
    water_ml = base_water * multiplier

    return round(water_ml / 1000, 1)  # в литрах