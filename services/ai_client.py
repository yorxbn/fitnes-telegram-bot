import aiohttp
import json
from config import AI_API_KEY, AI_API_URL, AI_MODEL

class AIClient:
    def __init__(self):
        self.api_url = AI_API_URL
        self.api_key = AI_API_KEY
        self.model = AI_MODEL
    
    async def generate_training_plan(self, prompt: str) -> str:
        if not self.api_key:
            return "Ошибка: AI API ключ не настроен. Добавьте AI_API_KEY в .env файл"
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты эксперт по фитнесу. Создавай реалистичные планы тренировок для Telegram бота."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 1500,
            "temperature": 0.7
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(self.api_url, json=payload, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['choices'][0]['message']['content']
                    else:
                        error_text = await response.text()
                        return f"Ошибка AI API ({response.status}): {error_text}"
            except Exception as e:
                return f"Ошибка подключения: {str(e)}"
    
    async def generate_nutrition_plan(self, prompt: str) -> str:
        return await self.generate_training_plan(prompt)