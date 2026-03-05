"""
API Module - Cloud Version
"""

import sys
from pathlib import Path
from typing import Dict, Any

BOT_DIR = Path(__file__).parent
sys.path.insert(0, str(BOT_DIR))

from sonic_core import get_response as sonic_get_response


class SonicAPI:
    def __init__(self, cfg):
        self.config = cfg
    
    def process_message(self, message: str, chat_id: int = None, 
                        username: str = None, source: str = "telegram") -> Dict[str, Any]:
        return sonic_get_response(message, chat_id)
    
    def get_voice_reply(self, text: str, lang: str = "hi") -> bytes:
        return None


_sonic_api = None


def get_sonic_api(cfg):
    global _sonic_api
    if _sonic_api is None:
        _sonic_api = SonicAPI(cfg)
    return _sonic_api

