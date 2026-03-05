"""
Sonic Core API - Cloud Version
"""

import os
import re
import json
import time
import requests
from pathlib import Path
from typing import Dict, Any


class Config:
    def __init__(self):
        self.openrouter_api_key = os.environ.get(
            "OPENROUTER_API_KEY",
            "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"
        )
        
        self.huggingface_api_key = os.environ.get(
            "HUGGINGFACE_API_KEY",
            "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"
        )
        
        self.openweather_api_key = os.environ.get(
            "OPENWEATHER_API_KEY",
            "962e7c71b65b9583853fc638f284c514"
        )
        
        self.searchapi_api_key = os.environ.get(
            "SEARCHAPI_API_KEY",
            "NiiJBjeq2gJemnychqN3MqR8"
        )


class MemoryService:
    def __init__(self, data_dir: Path = None):
        self.data_dir = data_dir or Path(__file__).parent
        self.memory_file = self.data_dir / "telegram_memory.json"
        self.memory = self._load()
    
    def _load(self) -> dict:
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save(self):
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=2)
    
    def set_user_info(self, chat_id: int, name: str = None, city: str = None):
        key = str(chat_id)
        if key not in self.memory:
            self.memory[key] = {}
        
        if name:
            self.memory[key]['name'] = name
        if city:
            self.memory[key]['city'] = city
        
        self._save()
    
    def get_user_info(self, chat_id: int) -> dict:
        return self.memory.get(str(chat_id), {})


def call_openrouter(messages: list, timeout: int = 20) -> tuple:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.openrouter_api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "openai/gpt-4o-mini",
        "messages": messages
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=timeout)
        if response.status_code == 200:
            result = response.json()
            return result["choices"][0]["message"]["content"], None
        else:
            return None, f"Error: {response.status_code}"
    except Exception as e:
        return None, str(e)


def open_app(app_name: str) -> str:
    app_links = {
        "youtube": "https://youtube.com",
        "whatsapp": "whatsapp://",
        "instagram": "instagram://",
        "facebook": "fb://",
        "twitter": "twitter://",
        "chrome": "googlechrome://",
        "maps": "maps://",
        "gmail": "googlegmail://",
        "spotify": "spotify://",
    }
    
    app_lower = app_name.lower().strip()
    
    if app_lower in app_links:
        url = app_links[app_lower]
        if url.startswith("http"):
            return f"Opening {app_name}: {url}"
        else:
            return f"Opening {app_name} app on your mobile..."
    
    search_url = f"https://google.com/search?q={app_name.replace(' ', '+')}+app"
    return f"Searching for {app_name} app: {search_url}"


def play_youtube(video: str) -> str:
    if not video:
        return "Please provide a video name or song."
    
    if "youtube.com" in video or "youtu.be" in video:
        return f"Opening YouTube: {video}"
    
    search_query = video.replace(' ', '+')
    youtube_url = f"https://www.youtube.com/results?search_query={search_query}"
    
    return f"Opening YouTube and searching for '{video}': {youtube_url}"


def process_message(message: str, chat_id: int = None, memory: MemoryService = None) -> Dict[str, Any]:
    message = message.strip()
    if not message:
        return {"response": "No message provided.", "spoken_response": "No message provided."}
    
    user_info = memory.get_user_info(chat_id) if memory else {}
    user_name = user_info.get('name', '')
    user_city = user_info.get('city', '')
    msg_lower = message.lower()
    
    # Premium features inquiry
    if any(x in msg_lower for x in ['premium', 'features', 'what can you do', 'your features']):
        return {
            "response": PREMIUM_FEATURES_TEXT,
            "spoken_response": "I have many premium features including PC control, mobile app control, and more!"
        }
    
    # PC control
    if any(x in msg_lower for x in ['pc control', 'control pc', 'screenshot', 'shutdown', 'restart', 'lock']):
        return {
            "response": PC_CONTROL_TEXT,
            "spoken_response": "I can control your PC remotely!"
        }
    
    # Open app
    if msg_lower.startswith('open '):
        app_name = msg_lower.replace('open ', '').strip()
        if app_name:
            result = open_app(app_name)
            return {"response": result, "spoken_response": f"Opening {app_name}"}
    
    # Play YouTube
    if msg_lower.startswith('play ') and len(msg_lower) > 5:
        video = msg_lower[5:].strip()
        result = play_youtube(video)
        return {"response": result, "spoken_response": f"Playing {video}"}
    
    # Weather
    if 'weather' in message.lower():
        city = user_city
        
        if not city:
            match = re.search(r'weather\s+(?:in|at|for)?\s*(.+)', message, re.IGNORECASE)
            if match:
                city = match.group(1).strip()
        
        if city:
            weather = get_weather(city)
            return {"response": weather, "spoken_response": weather}
        else:
            return {
                "response": "Please tell me your city or use /weather <cityname>",
                "spoken_response": "Tell me your city"
            }
    
    # Search
    if 'search' in message.lower() or message.lower().startswith('find'):
        query = message.lower()
        query = re.sub(r'^(search\s+(for)?|find\s+)', '', query)
        results = web_search(query)
        return {"response": results, "spoken_response": results[:200]}
    
    # News
    if 'news' in message.lower() or 'headlines' in message.lower():
        topic = message.lower().replace('news', '').replace('headlines', '').strip()
        if not topic:
            topic = "latest"
        news = get_news(topic)
        return {"response": news, "spoken_response": news}
    
    # Time
    if 'time' in message.lower():
        from datetime import datetime
        now = datetime.now().strftime("%I:%M %p")
        return {"response": f"The current time is {now}", "spoken_response": f"It's {now}"}
    
    # Who created
    if 'who made you' in message.lower() or 'who created you' in message.lower():
        return {
            "response": "I was created by Krishna Sir! He is my developer and creator.",
            "spoken_response": "Krishna Sir created me"
        }
    
    # My name
    if 'my name' in message.lower():
        if user_name:
            return {"response": f"Your name is {user_name}.", "spoken_response": f"Your name is {user_name}"}
        return {"response": "I don't know your name yet. Just tell me your name!", "spoken_response": "Tell me your name"}
    
    # My city
    if 'my city' in message.lower():
        if user_city:
            return {"response": f"You live in {user_city}.", "spoken_response": f"You live in {user_city}"}
        return {"response": "I don't know your city yet. Just tell me your city name!", "spoken_response": "Tell me your city"}
    
    # AI Response
    system_prompt = f"""You are Sonic, a friendly AI assistant created by Krishna Sir.
You are helpful, polite, and concise."""
    
    if user_name:
        system_prompt += f" The user's name is {user_name}. Use their name in responses."
    if user_city:
        system_prompt += f" The user lives in {user_city}."
    
    content, error = call_openrouter([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": message}
    ])
    
    if error:
        return {"response": f"Sorry, I encountered an error: {error}", "spoken_response": "Sorry, error occurred"}
    
    spoken = translate_to_hindi(content)
    
    return {
        "response": content,
        "spoken_response": spoken
    }


def get_weather(city: str) -> str:
    if not city:
        return "Please specify a city."
    
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={config.openweather_api_key}&units=metric"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get("cod") == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            humidity = data["main"]["humidity"]
            return f"Weather in {city}: {desc}, Temperature: {temp}°C, Humidity: {humidity}%"
        else:
            return f"Could not find weather for {city}. Please check the city name."
    except Exception as e:
        return f"Error getting weather: {e}"


def get_news(topic: str) -> str:
    if not config.searchapi_api_key:
        return "News API not configured."
    
    url = "https://www.searchapi.io/api/v1/search"
    params = {
        "engine": "google",
        "q": f"{topic} news",
        "tbm": "nws",
        "api_key": config.searchapi_api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        results = []
        if "organic_results" in data:
            for item in data["organic_results"][:5]:
                title = item.get("title", "")
                source = item.get("source", "")
                results.append(f"- {title} ({source})")
        
        if results:
            return "Latest News:\n\n" + "\n".join(results)
        return "No news found."
    except Exception as e:
        return f"Error getting news: {e}"


def web_search(query: str) -> str:
    if not config.searchapi_api_key:
        return "Search API not configured."
    
    url = "https://www.searchapi.io/api/v1/search"
    params = {
        "engine": "google",
        "q": query,
        "api_key": config.searchapi_api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()
        
        results = []
        if "organic_results" in data:
            for item in data["organic_results"][:5]:
                title = item.get("title", "")
                link = item.get("link", "")
                snippet = item.get("snippet", "")
                results.append(f"{title}\n{snippet}\n{link}\n")
        
        if results:
            return "\n\n".join(results)
        return "No results found."
    except Exception as e:
        return f"Error searching: {e}"


def translate_to_hindi(text: str) -> str:
    if not text:
        return ""
    
    content, _ = call_openrouter([
        {"role": "system", "content": "Translate to Hindi. Return only Hindi text."},
        {"role": "user", "content": text[:500]}
    ])
    
    return content or text


# Premium Features Text
PREMIUM_FEATURES_TEXT = """💎 PREMIUM FEATURES - Sonic AI 💎

🚀 PC Control through Mobile:
• Take screenshot of your PC
• Shutdown your PC remotely
• Restart your PC
• Lock your PC

📱 Mobile App Control:
Just say "Open YouTube" or "Open WhatsApp" and I'll open it on your phone!

🎵 YouTube Control:
• "Play [song name]" - Opens YouTube
• "Play [video name]" - Plays video

🌤️ Weather:
I'll automatically use your saved city!

🔍 Web Search:
Ask me anything and I'll search for you!

Ask Krishna Sir to activate PREMIUM features!"""

# PC Control Text
PC_CONTROL_TEXT = """💻 PC Control Features:

• /screenshot - Take screenshot of your PC
• /shutdown - Shutdown your PC
• /restart - Restart your PC
• /lock - Lock your PC

📱 Mobile Control:
• Say "Open YouTube" - Opens on your phone
• Say "Open WhatsApp" - Opens WhatsApp

Contact Krishna Sir for premium activation."""


# Global
config = Config()
memory_service = MemoryService()


def get_response(message: str, chat_id: int = None) -> Dict[str, Any]:
    return process_message(message, chat_id, memory_service)


__all__ = [
    'config',
    'memory_service', 
    'process_message',
    'get_response',
    'get_weather',
    'get_news',
    'web_search'
]

