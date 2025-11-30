import aiohttp
import json
from typing import Optional
from config import AI_API_URL, AI_API_KEY

class AIClient:
    def __init__(self):
        self.api_url = AI_API_URL
        self.api_key = AI_API_KEY
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def generate_training_plan(self, prompt: str) -> str:
        """Генерация плана тренировки через AI API"""
        payload = {
            "model": "gpt-4o-mini",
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
        
        async with self.session.post(self.api_url, json=payload, headers=headers) as response:
            if response.status == 200:
                data = await response.json()
                return data['choices'][0]['message']['content']
            else:
                raise Exception(f"AI API error: {response.status}")
    
    async def generate_nutrition_plan(self, prompt: str) -> str:
        """Генерация плана питания"""
        # Аналогичная логика
        pass

