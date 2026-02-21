# =========================
# VibrixMafia - Main App
# =========================

import time
import logging
import telebot

from config import TOKEN
from handlers import register_handlers


# =========================
# LOGGING
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# =========================
# BOT INIT
# =========================
bot = telebot.TeleBot(TOKEN, parse_mode="HTML")


# =========================
# GET BOT USERNAME
# =========================
try:
    BOT_USERNAME = bot.get_me().username
    print(f"Bot username: @{BOT_USERNAME}")
except Exception as e:
    print("Bot username olishda xato:", e)
    BOT_USERNAME = None


# =========================
# REGISTER HANDLERS
# =========================
register_handlers(bot, BOT_USERNAME)


# =========================
# START POLLING
# =========================
try:
    bot.remove_webhook()
except:
    pass

time.sleep(1)

print("🚀 VibrixMafia bot ishga tushdi!")

while True:
    try:
        bot.infinity_polling(
            timeout=60,
            long_polling_timeout=60,
            skip_pending=True
        )
    except KeyboardInterrupt:
        print("⛔ Bot to‘xtatildi (Ctrl+C).")
        break
    except Exception as e:
        print("⚠️ Polling xatosi:", e)
        time.sleep(3)