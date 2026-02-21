# =========================
# VibrixMafia - Game System
# =========================

import random
import threading
from telebot import types
from config import (
    MIN_PLAYERS,
    NIGHT_TIME,
    VOTE_TIME,
    OWNER_ID,
    KOMISSAR_MAX_MISTAKES,
    KOMISSAR_PUNISH_MESSAGE,
    LEAVE_MESSAGE_TEMPLATE
)
from utils import name_of, send_night, send_day, pin_message, unpin_all

games = {}  # chat_id -> game state


# =========================
# ROLE CONFIG
# =========================

MAFIA_SIDE = {"Don", "Mafiya"}
TOWN_SIDE = {"Doktor", "Tinch axoli"}

ROLE_EMOJI = {
    "Don": "🤵🏻",
    "Mafiya": "🦹🏻",
    "Komissar": "🕵🏼",
    "Doktor": "👨🏼‍⚕️",
    "Kezuvchi": "💃",
    "Tinch axoli": "👨🏼",
}


# =========================
# CREATE LOBBY
# =========================

def create_lobby(bot, message):
    chat_id = message.chat.id

    if chat_id in games:
        bot.send_message(chat_id, "⚠️ O‘yin allaqachon mavjud.")
        return

    games[chat_id] = {
        "players": [],
        "roles": {},
        "alive": [],
        "phase": "lobby",
        "kom_mistakes": {},
        "doctor_self_used": set(),
        "actions": {},
        "votes": {},
        "voted": set(),
        "lobby_msg_id": None
    }

    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton(
        "🎯 Qo‘shilish",
        url=f"https://t.me/{bot.get_me().username}?start=join_{chat_id}"
    ))

    msg = bot.send_message(
        chat_id,
        "🎮 <b>Ro‘yxatdan o‘tish boshlandi!</b>\n\nHozircha hech kim yo‘q.",
        reply_markup=kb,
        parse_mode="HTML"
    )

    games[chat_id]["lobby_msg_id"] = msg.message_id
    pin_message(bot, chat_id, msg.message_id)


# =========================
# JOIN PLAYER
# =========================

def join_player(bot, user, chat_id):
    if chat_id not in games:
        return False

    g = games[chat_id]

    if g["phase"] != "lobby":
        return False

    if user.id in g["players"]:
        return False

    g["players"].append(user.id)

    update_lobby_text(bot, chat_id)
    return True


def update_lobby_text(bot, chat_id):
    g = games[chat_id]

    if not g["players"]:
        text = "🎮 <b>Ro‘yxatdan o‘tish boshlandi!</b>\n\nHozircha hech kim yo‘q."
    else:
        names = []
        for uid in g["players"]:
            names.append(name_of(bot, uid))

        text = (
            "🎮 <b>Ro‘yxatdan o‘tish davom etmoqda!</b>\n\n"
            "Ro‘yxatdan o‘tganlar:\n\n"
            + ", ".join(names)
            + f"\n\nJami: {len(g['players'])} ta"
        )

    try:
        bot.edit_message_text(
            text,
            chat_id,
            g["lobby_msg_id"],
            parse_mode="HTML"
        )
    except:
        pass


# =========================
# START GAME
# =========================

def start_game(bot, message):
    chat_id = message.chat.id

    if chat_id not in games:
        bot.send_message(chat_id, "❗ Avval /game yozing.")
        return

    g = games[chat_id]

    if g["phase"] != "lobby":
        bot.send_message(chat_id, "⚠️ O‘yin allaqachon boshlangan.")
        return

    if len(g["players"]) < MIN_PLAYERS:
        bot.send_message(chat_id, "❗ O‘yinchilar yetarli emas.")
        return

    unpin_all(bot, chat_id)

    assign_roles(g)
    g["alive"] = g["players"].copy()
    g["phase"] = "night"

    # Send roles
    for uid in g["alive"]:
        role = g["roles"][uid]
        emoji = ROLE_EMOJI.get(role, "🎭")
        try:
            bot.send_message(uid, f"{emoji} Sizning rolingiz: <b>{role}</b>", parse_mode="HTML")
        except:
            pass

    start_night(bot, chat_id)


def assign_roles(g):
    players = g["players"].copy()
    random.shuffle(players)

    roles = ["Don", "Komissar", "Doktor", "Kezuvchi"]

    while len(roles) < len(players):
        roles.append("Tinch axoli")

    random.shuffle(roles)

    for uid, role in zip(players, roles):
        g["roles"][uid] = role


# =========================
# NIGHT
# =========================

def start_night(bot, chat_id):
    g = games[chat_id]
    g["phase"] = "night"
    g["actions"] = {"kill": None, "heal": None, "shoot": {}, "check": {}}

    send_night(bot, chat_id, "🌑 Tun boshlandi...")

    threading.Timer(NIGHT_TIME, resolve_night, args=[bot, chat_id]).start()


# =========================
# RESOLVE NIGHT
# =========================

def resolve_night(bot, chat_id):
    g = games[chat_id]
    killed = []

    # Komissar check
    for kom_uid, target in g["actions"]["check"].items():
        role = g["roles"].get(target)
        emoji = ROLE_EMOJI.get(role, "🎭")
        try:
            bot.send_message(
                kom_uid,
                f"{name_of(bot, target)} — {emoji} <b>{role}</b>",
                parse_mode="HTML"
            )
        except:
            pass

    # Komissar shoot
    for kom_uid, target in g["actions"]["shoot"].items():
        role = g["roles"].get(target)
        if role in TOWN_SIDE:
            g["kom_mistakes"][kom_uid] = g["kom_mistakes"].get(kom_uid, 0) + 1

        if target in g["alive"]:
            killed.append(target)

    # Komissar punish
    for kom_uid, count in g["kom_mistakes"].items():
        if count >= KOMISSAR_MAX_MISTAKES and kom_uid in g["alive"]:
            killed.append(kom_uid)
            bot.send_message(chat_id, KOMISSAR_PUNISH_MESSAGE)

    # Apply deaths
    for uid in set(killed):
        if uid in g["alive"]:
            g["alive"].remove(uid)

    send_day(bot, chat_id, "☀️ Tong otdi...")

    check_win(bot, chat_id)


# =========================
# LEAVE
# =========================

def leave_game(bot, message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if chat_id not in games:
        return

    g = games[chat_id]

    if user_id not in g["alive"]:
        return

    role = g["roles"][user_id]
    emoji = ROLE_EMOJI.get(role, "🎭")

    g["alive"].remove(user_id)

    text = LEAVE_MESSAGE_TEMPLATE.format(
        name=name_of(bot, user_id),
        emoji=emoji,
        role=role
    )

    bot.send_message(chat_id, text)

    check_win(bot, chat_id)


# =========================
# STOP
# =========================

def stop_game(bot, message):
    chat_id = message.chat.id

    if chat_id not in games:
        return

    games.pop(chat_id)
    bot.send_message(chat_id, "🛑 O‘yin to‘xtatildi.")


# =========================
# WIN CHECK
# =========================

def check_win(bot, chat_id):
    g = games[chat_id]

    mafia_alive = [u for u in g["alive"] if g["roles"][u] in MAFIA_SIDE]

    if not mafia_alive:
        bot.send_message(chat_id, "🏆 Tinch taraf yutdi!")
        games.pop(chat_id)
        return True

    if len(g["alive"]) == 1:
        last = g["alive"][0]
        if g["roles"][last] in MAFIA_SIDE:
            bot.send_message(chat_id, "🏆 Don taraf yutdi!")
        else:
            bot.send_message(chat_id, "🏆 Tinch taraf yutdi!")
        games.pop(chat_id)
        return True

    return False