def calculate_kbj(weight: float, height: float, age: int, gender: str, activity_level: str, goal: str = 'поддержание') -> dict:
    if gender.lower() == 'мужчина':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    activity_multipliers = {
        'низкая': 1.2,
        'средняя': 1.55,
        'высокая': 1.725,
        'очень высокая': 1.9
    }
    
    tdee = bmr * activity_multipliers.get(activity_level, 1.55)
    
    goal_multipliers = {
        'похудение': 0.8,
        'поддержание': 1.0,
        'набор': 1.2
    }
    
    calories = int(tdee * goal_multipliers.get(goal, 1.0))
    
    if goal == 'похудение':
        protein_ratio = 0.40
        fat_ratio = 0.25
        carbs_ratio = 0.35
    elif goal == 'набор':
        protein_ratio = 0.30
        fat_ratio = 0.25
        carbs_ratio = 0.45
    else:
        protein_ratio = 0.25
        fat_ratio = 0.25
        carbs_ratio = 0.50
    
    kbju = {
        'calories': calories,
        'protein': int(calories * protein_ratio / 4),
        'fat': int(calories * fat_ratio / 9),
        'carbs': int(calories * carbs_ratio / 4)
    }
    
    return kbju