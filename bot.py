""""
Sonic AI Telegram Bot - CLOUD VERSION
For hosting on Render/Railway/PythonAnywhere
"""

import os
import sys
import json
from pathlib import Path
from flask import Flask, request, jsonify
import requests

# Setup path
BOT_DIR = Path(__file__).parent
sys.path.insert(0, str(BOT_DIR))

# Import bot modules
from config import BotConfig
from api import get_sonic_api
from handlers import CommandHandlers
from sonic_core import get_response, memory_service

app = Flask(__name__)

# Initialize bot
bot_config = BotConfig()
bot_api = get_sonic_api(bot_config)
bot_handlers = CommandHandlers(None, bot_config, bot_api)

BASE_URL = f"https://api.telegram.org/bot{bot_config.bot_token}"


def send_message(chat_id, text):
    """Send message to user."""
    try:
        requests.post(f"{BASE_URL}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
    except:
        pass


def send_typing(chat_id):
    """Send typing action."""
    try:
        requests.post(f"{BASE_URL}/sendChatAction", json={"chat_id": chat_id, "action": "typing"}, timeout=5)
    except:
        pass


@app.route('/')
def index():
    return jsonify({"status": "ok", "bot": "Sonic AI Telegram Bot", "version": "2.0"})


@app.route('/health')
def health():
    return jsonify({"status": "healthy"})


@app.route(f'/webhook/{bot_config.bot_token}', methods=['POST'])
def webhook():
    """Handle incoming Telegram updates."""
    try:
        update = request.get_json()
        if not update:
            return jsonify({"error": "No data"}), 400
        
        message = update.get("message") or update.get("edited_message") or {}
        if not message:
            return jsonify({"ok": True})
        
        chat = message.get("chat", {})
        chat_id = chat.get("id")
        text = message.get("text", "")
        
        user = message.get("from", {})
        username = user.get("username")
        first_name = user.get("first_name")
        
        bot_config.add_user(chat_id, username, first_name)
        
        if not bot_config.is_allowed(chat_id):
            send_message(chat_id, "Unauthorized.")
            return jsonify({"ok": True})
        
        # Handle commands
        if text.startswith('/'):
            parts = text[1:].split(' ', 1)
            command = parts[0].lower()
            args = parts[1].split() if len(parts) > 1 else []
            
            if command in bot_handlers.commands:
                send_typing(chat_id)
                result = bot_handlers.commands[command](update, args)
                if result:
                    send_message(chat_id, result)
        else:
            # Check onboarding
            if chat_id in bot_handlers.onboarding:
                result = bot_handlers._check_onboarding_message(update, text, chat_id)
                if result:
                    send_message(chat_id, result)
                    return jsonify({"ok": True})
            
            # Normal message - use AI
            send_typing(chat_id)
            result = get_response(text, chat_id)
            response = result.get('response', 'No response')
            send_message(chat_id, response)
        
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/setwebhook')
def set_webhook_route():
    """Set webhook URL."""
    # Get webhook URL from env or query parameter
    webhook_url = os.environ.get('RENDER_EXTERNAL_URL') or os.environ.get('WEBHOOK_URL') or request.args.get('url')
    
    if not webhook_url:
        # Try to get from request host
        webhook_url = request.host_url.rstrip('/')
    
    # Build full webhook URL
    full_url = f"{webhook_url}/webhook/{bot_config.bot_token}"
    
    try:
        response = requests.post(f"{BASE_URL}/setWebhook", json={"url": full_url}, timeout=15)
        result = response.json()
        
        if result.get('ok'):
            return f"""✅ Webhook Set Successfully!

<b>Bot URL:</b> {full_url}

Now go to Telegram and send /start to @SonicSyncBot!

<i>Deployed by Arnicka Studios</i>"""
        else:
            return f"❌ Error: {result.get('description', 'Unknown error')}"
    except Exception as e:
        return f"❌ Error: {str(e)}"


@app.route('/setwebhook', methods=['POST'])
def set_webhook_post():
    """Set webhook via POST."""
    return set_webhook_route()


if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    print(f"Starting Sonic AI Bot on port {port}")
    app.run(host="0.0.0.0", port=port)



