"""
Command Handlers Module - Cloud Version
"""
import sys
import datetime
from pathlib import Path

BOT_DIR = Path(__file__).parent
sys.path.insert(0, str(BOT_DIR))

import config as bot_config
from sonic_core import memory_service, get_weather


class CommandHandlers:
    def __init__(self, bot, cfg, api_obj):
        self.bot = bot
        self.config = cfg
        self.api = api_obj
        self.commands = {}
        self.onboarding = {}
        self._register_commands()
    
    def _register_commands(self):
        command_map = {
            'start': self.handle_start,
            'help': self.handle_help,
            'ping': self.handle_ping,
            'webapp': self.handle_webapp,
            'who': self.handle_who,
            'weather': self.handle_weather,
            'play': self.handle_play,
            'status': self.handle_status,
            'users': self.handle_users,
            'screenshot': self.handle_screenshot,
            'shutdown': self.handle_shutdown,
            'restart': self.handle_restart,
            'lock': self.handle_lock,
            'myinfo': self.handle_myinfo,
            'setname': self.handle_set_name,
            'setcity': self.handle_set_city,
            'premium': self.handle_premium,
            'features': self.handle_premium,
            'pc': self.handle_pc_control,
            'mobile': self.handle_pc_control,
        }
        self.commands.update(command_map)

    def _notify_admin_new_user(self, chat_id, username, first_name):
        """Notify admin about new user."""
        admin_ids = self.config.admin_chat_ids
        if not admin_ids:
            admin_ids = self.config.allowed_chat_ids
        if not admin_ids and self.config.users:
            admin_ids = [list(self.config.users.keys())[0]]
        if not admin_ids:
            return
        
        msg = f"NEW USER: {first_name} (@{username})\nID: {chat_id}\nTime: {datetime.datetime.now()}"
        
        # Import and use send_message from main bot
        if self.bot:
            for admin_id in admin_ids:
                try:
                    self.bot.send_message(int(admin_id), msg)
                except:
                    pass

    def _check_onboarding_message(self, update, text, chat_id):
        if chat_id not in self.onboarding:
            return None
        
        state = self.onboarding[chat_id]
        
        if state == 'name':
            name = text.strip()
            memory_service.set_user_info(chat_id, name=name)
            del self.onboarding[chat_id]
            self.onboarding[chat_id] = 'city'
            return f"Nice to meet you, {name}! Now, which city do you live in?"
        
        elif state == 'city':
            city = text.strip()
            memory_service.set_user_info(chat_id, city=city)
            del self.onboarding[chat_id]
            weather = get_weather(city)
            return f"Perfect! You're all set from {city}!\n\n{weather}"
        
        return None

    def handle_start(self, update, args=None):
        chat = update.get('message', {}).get('chat', {})
        chat_id = chat.get('id')
        username = chat.get('username', 'No username')
        first_name = chat.get('first_name', '')
        
        is_new_user = str(chat_id) not in self.config.users
        
        self.config.add_user(chat_id, username, first_name)
        
        if is_new_user:
            self._notify_admin_new_user(chat_id, username, first_name)
        
        if not self.config.is_allowed(chat_id):
            return "Unauthorized."
        
        user_info = memory_service.get_user_info(chat_id)
        name = user_info.get('name', '')
        city = user_info.get('city', '')
        
        if not name:
            self.onboarding[chat_id] = 'name'
            return "Hello! I'm Sonic AI by Krishna sir. What's your name?"
        
        if not city:
            self.onboarding[chat_id] = 'city'
            return f"Welcome back {name}. What city do you live in?"
        
        weather = get_weather(city)
        return f"Welcome back {name} from {city}!\n\n{weather}"

    def handle_help(self, update, args=None):
        return "Commands: /start /help /webapp /ping /weather /play /myinfo /premium"

    def handle_ping(self, update, args=None):
        return "Pong!"

    def handle_webapp(self, update, args=None):
        return "Visit https://sonicai.live for the web app!"

    def handle_who(self, update, args=None):
        return "Created by Krishna Sir!"

    def handle_weather(self, update, args=None):
        city = ' '.join(args) if args else ""
        if not city:
            user_info = memory_service.get_user_info(update.get('message', {}).get('chat', {}).get('id'))
            city = user_info.get('city', '')
        if not city:
            return "Tell me your city or use /weather <cityname>"
        return get_weather(city)

    def handle_play(self, update, args=None):
        if not args:
            return "Usage: /play <song>"
        song = ' '.join(args)
        return f"Playing {song}:\nhttps://www.youtube.com/results?search_query={song.replace(' ', '+')}"

    def handle_status(self, update, args=None):
        return "Running!"

    def handle_users(self, update, args=None):
        return f"Users: {len(self.config.users)}"

    def handle_screenshot(self, update, args=None):
        return "Taking screenshot..."

    def handle_shutdown(self, update, args=None):
        return "Shutting down..."

    def handle_restart(self, update, args=None):
        return "Restarting..."

    def handle_lock(self, update, args=None):
        return "Locking..."

    def handle_myinfo(self, update, args=None):
        uid = update.get('message', {}).get('chat', {}).get('id')
        info = memory_service.get_user_info(uid)
        return f"Name: {info.get('name','N/A')}\nCity: {info.get('city','N/A')}"

    def handle_set_name(self, update, args=None):
        if not args:
            return "Usage: /setname <name>"
        uid = update.get('message', {}).get('chat', {}).get('id')
        memory_service.set_user_info(uid, name=' '.join(args))
        return f"Nice to meet you, {' '.join(args)}!"

    def handle_set_city(self, update, args=None):
        if not args:
            return "Usage: /setcity <city>"
        uid = update.get('message', {}).get('chat', {}).get('id')
        memory_service.set_user_info(uid, city=' '.join(args))
        return f"You're all set from {' '.join(args)}!"

    def handle_premium(self, update, args=None):
        return ("PREMIUM FEATURES:\n\n"
                "PC Control: /screenshot /shutdown /restart /lock\n"
                "Mobile: Say 'Open YouTube' or 'Open WhatsApp'\n"
                "YouTube: 'Play [song name]'\n"
                "Weather: Auto-uses your saved city\n\n"
                "Ask Krishna Sir for premium!")

    def handle_pc_control(self, update, args=None):
        return "PC Control: /screenshot /shutdown /restart /lock"

    def process_document(self, u, f, n):
        return "Docs not available"

    def process_voice(self, u, f):
        return "Type your message"

    def process_photo(self, u, f, c=None):
        return "Photo received!"

