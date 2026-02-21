# =========================
# CONFIGURATION FILE
# VibrixMafiaBot
# =========================

import os

# =========================
# BOT TOKEN
# =========================
# Tavsiya: TOKEN ni .env yoki system environment orqali berish
TOKEN = os.getenv("BOT_TOKEN")

# Agar environment ishlatmasang vaqtincha:
# TOKEN = "BU YERGA YANGI TOKEN"

# =========================
# OWNER (FULL ACCESS)
# =========================
OWNER_ID = 6603270992  # o'zingning ID

# =========================
# GAME SETTINGS
# =========================

MIN_PLAYERS = 4          # minimal o'yinchi
NIGHT_TIME = 30          # tun (sekund)
DAY_TIME = 60            # kun (sekund)
VOTE_TIME = 25           # ovoz berish (sekund)

# =========================
# AUTO PIN SYSTEM
# =========================

AUTO_PIN = True          # o'yin xabarini qadash
AUTO_REFRESH_PIN = True  # har bir bosqichda yangilab qadash

# =========================
# IMAGES
# =========================

TUN_IMAGE = "Tun.jpg"
TONG_IMAGE = "Tong.jpg"

# =========================
# SECURITY
# =========================

ONLY_OWNER_CAN_STOP = False
# Agar True qilinsa faqat OWNER /stop qila oladi

ALLOW_OWNER_GLOBAL_CONTROL = True
# OWNER boshqa guruhlarda admin bo'lmasa ham /start /stop ishlata oladi

# =========================
# SHOP SETTINGS
# =========================

ENABLE_SHOP = True
ENABLE_CHESTS = True

# =========================
# DEBUG MODE
# =========================

DEBUG = False