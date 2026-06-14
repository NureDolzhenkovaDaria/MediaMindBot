import os
from flask import Flask, request
import telebot
from dotenv import load_dotenv
from ai_engine import AIEngine
import bot_handlers

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

app = Flask(__name__)
bot = telebot.TeleBot(TOKEN, threaded=False)

ai_engine = AIEngine()

bot_handlers.register_handlers(bot, ai_engine)

@app.route('/')
def index():
    return "<h1>MediaMind Bot Server Uptime!</h1>"

if __name__ == '__main__':
    print("Бот успішно запущений та слухає запити у Telegram...")
    bot.infinity_polling()