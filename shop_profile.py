# =========================
# VibrixMafia - Shop & Profile
# =========================

from telebot import types
from db import get_user, save_db, db


# =========================
# PROFILE TEXT
# =========================

def profile_text(user):
    faol = user["faol_rol"] if user["faol_rol"] else "Yo‘q"

    return f"""
👤  <b>{user['name']}</b>

💵 Dollar: {user['dollar']}
💎 Olmos: {user['olmos']}

🛡 Himoya: {user['himoya']}
📁 Hujjat: {user['hujjat']}
⚖️ Osishdan himoya: {user['osish_himoya']}
⛑️ Qotildan himoya: {user['qotil_himoya']}
🔫 Miltiq: {user['miltiq']}
💊 Doridan himoya: {user['dori_himoya']}
🎭 Maska: {user['maska']}
🪤 Sirpanishdan himoya: {user['sirpanish_himoya']}
🔰 Geroydan himoya: {user['geroy_himoya']}

🎯 G‘alaba: {user['galaba']}
🎲 Barcha o‘yinlar: {user['oyinlar']}

🃏 Faol rol: {faol}
"""


# =========================
# MAIN SHOP MENU
# =========================

def shop_main_kb():
    kb = types.InlineKeyboardMarkup(row_width=2)

    kb.add(
        types.InlineKeyboardButton("🛒 Do‘kon", callback_data="shop:items"),
        types.InlineKeyboardButton("💱 Dollar → Olmos", callback_data="shop:exchange")
    )

    kb.add(
        types.InlineKeyboardButton("🎁 Sandiqlar", callback_data="shop:chests"),
        types.InlineKeyboardButton("⬅️ Orqaga", callback_data="shop:back")
    )

    return kb


# =========================
# ITEMS
# =========================

ITEMS = {
    "himoya": ("🛡 Himoya", 200, "dollar"),
    "hujjat": ("📁 Hujjat", 190, "dollar"),
    "osish_himoya": ("⚖️ Osishdan himoya", 1, "olmos"),
    "miltiq": ("🔫 Miltiq", 1, "olmos"),
    "dori_himoya": ("💊 Doridan himoya", 100, "dollar"),
    "maska": ("🎭 Maska", 100, "dollar"),
    "qotil_himoya": ("⛑️ Qotildan himoya", 2, "olmos"),
    "sirpanish_himoya": ("🪤 Sirpanishdan himoya", 1000, "dollar"),
    "geroy_himoya": ("🔰 Geroydan himoya", 7, "olmos"),
}


def items_kb():
    kb = types.InlineKeyboardMarkup(row_width=1)

    for key, (label, price, cur) in ITEMS.items():
        icon = "💵" if cur == "dollar" else "💎"
        kb.add(
            types.InlineKeyboardButton(
                f"{label} — {price} {icon}",
                callback_data=f"shop:buy:{key}"
            )
        )

    kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="shop:back"))
    return kb


# =========================
# BUY ITEM
# =========================

def buy_item(user_id, key):
    if key not in ITEMS:
        return False, "❌ Item topilmadi."

    user = get_user(user_id)
    if not user:
        return False, "❌ Foydalanuvchi topilmadi."

    label, price, currency = ITEMS[key]

    if user[currency] < price:
        return False, "❌ Pul yetarli emas."

    user[currency] -= price
    user[key] += 1

    save_db()

    return True, f"✅ {label} sotib olindi!"


# =========================
# EXCHANGE (Dollar → Olmos)
# =========================

EXCHANGE_RATES = [
    (250, 1),
    (500, 2),
    (750, 3),
    (1000, 4),
    (5000, 18),
    (10000, 30),
]


def exchange_kb():
    kb = types.InlineKeyboardMarkup(row_width=1)

    for dollar, diamond in EXCHANGE_RATES:
        kb.add(
            types.InlineKeyboardButton(
                f"{dollar}$ → {diamond}💎",
                callback_data=f"shop:exchange:{dollar}:{diamond}"
            )
        )

    kb.add(types.InlineKeyboardButton("⬅️ Orqaga", callback_data="shop:back"))
    return kb


def exchange_money(user_id, dollar, diamond):
    user = get_user(user_id)
    if not user:
        return False, "❌ Foydalanuvchi topilmadi."

    if user["dollar"] < dollar:
        return False, "❌ Dollar yetarli emas."

    user["dollar"] -= dollar
    user["olmos"] += diamond

    save_db()
    return True, f"✅ {diamond}💎 olindi!"