# =========================
# VibrixMafia - Database
# =========================

import json
import os
import time
import threading

DB_FILE = "users.json"
lock = threading.Lock()

db = {}


# =========================
# LOAD DATABASE
# =========================
def load_db():
    global db

    if not os.path.exists(DB_FILE):
        db = {}
        save_db()
        return

    try:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            db = json.load(f)
    except Exception as e:
        print("DB load error:", e)
        db = {}
        save_db()


# =========================
# SAVE DATABASE (Thread Safe)
# =========================
def save_db():
    global db

    with lock:
        try:
            with open(DB_FILE, "w", encoding="utf-8") as f:
                json.dump(db, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print("DB save error:", e)


# =========================
# DEFAULT USER TEMPLATE
# =========================
def default_user(user):
    return {
        "name": user.first_name,
        "username": user.username,

        # balance
        "dollar": 0,
        "olmos": 0,

        # items
        "himoya": 0,
        "hujjat": 0,
        "osish_himoya": 0,
        "qotil_himoya": 0,
        "miltiq": 0,
        "dori_himoya": 0,
        "maska": 0,
        "sirpanish_himoya": 0,
        "geroy_himoya": 0,

        # stats
        "galaba": 0,
        "oyinlar": 0,

        # role
        "faol_rol": None,

        # meta
        "created_at": int(time.time())
    }


# =========================
# ENSURE USER EXISTS
# =========================
def ensure_user(user):
    global db

    user_id = str(user.id)

    if user_id not in db:
        db[user_id] = default_user(user)
        save_db()
    else:
        # Update name/username if changed
        db[user_id]["name"] = user.first_name
        db[user_id]["username"] = user.username

    return db[user_id]


# =========================
# GET USER
# =========================
def get_user(user_id):
    return db.get(str(user_id))


# =========================
# TOTAL USERS (for /status)
# =========================
def total_users():
    return len(db)


# =========================
# BALANCE FUNCTIONS
# =========================
def add_balance(user_id, currency, amount):
    user = get_user(user_id)
    if not user:
        return False

    if currency not in ["dollar", "olmos"]:
        return False

    user[currency] += amount
    save_db()
    return True


def remove_balance(user_id, currency, amount):
    user = get_user(user_id)
    if not user:
        return False

    if user[currency] < amount:
        return False

    user[currency] -= amount
    save_db()
    return True


# =========================
# INIT
# =========================
load_db()