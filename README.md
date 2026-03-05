# Sonic AI Telegram Bot - Cloud Version

![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![Flask](https://img.shields.io/badge/flask-2.0+-blue)

A powerful Telegram AI bot built with Python and Flask, ready for cloud deployment. Created by **Arnicka Studios** and **Krishna Sir**.

## 🏢 Arnicka Studios

**Arnicka Studios** - Innovating the Future of AI

Website: [arnickastudios.com](#)

## 📋 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🚀 Deploy to Render (FREE):

### Step 1: Upload to GitHub
- Create a new repository on [GitHub](https://github.com)
- Upload all files from this folder

### Step 2: Deploy to Render
1. Go to [render.com](https://render.com) and sign up with GitHub
2. Create "New Web Service"
3. Connect your GitHub repository
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
5. Click "Create Web Service"

### Step 3: Get Your URL
After deploy, you'll get a URL like: `https://your-app.onrender.com`

### Step 4: Set Telegram Webhook
Visit: `https://your-app.onrender.com/setwebhook?url=https://your-app.onrender.com`

### Step 5: Done! 🎉
Your bot runs 24/7 for FREE!

---

## ✨ Features

- ✅ **Smart Onboarding** - Asks user name & city on first message
- ✅ **Weather** - Automatically uses saved city
- ✅ **Premium Features** - Info about PC control and mobile features
- ✅ **Mobile App Control** - "Open YouTube", "Open WhatsApp", etc.
- ✅ **AI-Powered Responses** - Intelligent chat with OpenRouter
- ✅ **Web Search** - Automatic search when needed
- ✅ **News** - Get latest news
- ✅ **User Memory** - Remembers user preferences

---

## 📜 Commands

| Command | Description |
|---------|-------------|
| `/start` | Start the bot |
| `/help` | Show help |
| `/weather` | Get weather |
| `/play <song>` | Play on YouTube |
| `/myinfo` | View your profile |
| `/premium` | Premium features info |
| `/webapp` | Open web app |

---

## 🎯 Natural Language Features

The bot understands when you type naturally:

- "What's the weather?" → Uses your saved city
- "Open YouTube" → Opens YouTube
- "Play despacito" → Opens YouTube search
- "Search for Python tutorials" → Searches web
- "Tell me the news" → Gets latest news

---

## 📁 Files

```
sonicsyncbot/
├── bot.py          # Main Flask application
├── config.py       # Bot configuration
├── handlers.py     # Command handlers
├── sonic_core.py   # AI and API functions
├── api.py          # API wrapper
├── requirements.txt # Python dependencies
├── README.md       # This file
├── LICENSE         # MIT License
├── .gitignore     # Git ignore file
└── __init__.py    # Package init
```

---

## 🔧 Environment Variables (Optional)

You can set these on Render:

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | Server port | 5000 |
| `WEBHOOK_URL` | Your domain URL | - |
| `SONIC_TELEGRAM_BOT_TOKEN` | Telegram bot token | (pre-configured) |
| `OPENROUTER_API_KEY` | AI API key | (pre-configured) |

---

## 👨‍💻 Developed By

- **Krishna Sir** - Creator & Developer
- **Arnicka Studios** - Organization

---

## ⭐ Show Your Support

Give us a ⭐️ if you like this project!

---

**© 2024 Arnicka Studios. All rights reserved.**

