"""
Bot Configuration Module
"""

import os
import json
from pathlib import Path
from typing import Set

try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except:
    pass


class BotConfig:
    def __init__(self):
        self.base_dir = Path(__file__).parent
        self.data_dir = self.base_dir
        
        self.bot_token = os.environ.get(
            "SONIC_TELEGRAM_BOT_TOKEN",
            "8777610556:AAF_G78yx1s5d4jD3X05VjjS0890E1TGij0"
        )
        
        allowed_ids = os.environ.get("SONIC_TELEGRAM_ALLOWED_CHAT_IDS", "").strip()
        self.allowed_chat_ids: Set[str] = self._parse_chat_ids(allowed_ids)
        
        admin_ids = os.environ.get("SONIC_TELEGRAM_ADMIN_IDS", "").strip()
        self.admin_chat_ids: Set[str] = self._parse_chat_ids(admin_ids)
        
        self.users_file = self.base_dir / "telegram_users.json"
        self.logs_file = self.base_dir / "telegram_bot_logs.json"
        
        self.users = self._load_users()
        self.logs = []
    
    def _parse_chat_ids(self, raw: str) -> Set[str]:
        values = set()
        if not raw:
            return values
        for item in raw.split(","):
            item = item.strip()
            if item:
                try:
                    values.add(str(int(item)))
                except:
                    continue
        return values
    
    def _load_users(self) -> dict:
        if not self.users_file.exists():
            return {}
        try:
            with open(self.users_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def add_user(self, chat_id: int, username: str = None, first_name: str = None):
        chat_id_str = str(chat_id)
        if chat_id_str not in self.users:
            self.users[chat_id_str] = {
                "chat_id": chat_id,
                "username": username,
                "first_name": first_name,
                "last_seen": None,
                "message_count": 0,
                "is_admin": chat_id_str in self.admin_chat_ids
            }
        
        user = self.users[chat_id_str]
        if username:
            user["username"] = username
        if first_name:
            user["first_name"] = first_name
        user["last_seen"] = self._get_timestamp()
        user["message_count"] = user.get("message_count", 0) + 1
        
        self._save_users()
    
    def _save_users(self):
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self.users, f, indent=2)
        except:
            pass
    
    def is_allowed(self, chat_id: int) -> bool:
        if not self.allowed_chat_ids:
            return True
        return str(chat_id) in self.allowed_chat_ids
    
    def add_log(self, level: str, message: str, chat_id: int = None, username: str = None):
        import datetime
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "level": level,
            "message": message,
            "chat_id": chat_id,
            "username": username
        }
        self.logs.append(entry)
    
    @staticmethod
    def _get_timestamp() -> str:
        import datetime
        return datetime.datetime.now().isoformat()

