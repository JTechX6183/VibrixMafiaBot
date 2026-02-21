# =========================
# VibrixMafia - Handlers
# =========================

from telebot import types
from config import OWNER_ID
from db import ensure_user, total_users
import game
import shop_profile as sp
from help_text import HELP_TEXT, ROLES_TEXT


# =========================
# REGISTER HANDLERS
# =========================

def register_handlers(bot, bot_username=None):

    # =========================
    # /start
    # =========================
    @bot.message_handler(commands=["start"])
    def cmd_start(message):
        ensure_user(message.from_user)

        # PRIVATE JOIN SYSTEM
        if message.chat.type == "private":
            parts = message.text.split()

            # Deep link join
            if len(parts) > 1 and parts[1].startswith("join_"):
                chat_id = int(parts[1].replace("join_", ""))

                ok = game.join_player(bot, message.from_user, chat_id)

                if ok:
                    kb = types.InlineKeyboardMarkup()
                    kb.add(
                        types.InlineKeyboardButton(
                            "🏠 Guruhga o‘tish",
                            url=f"https://t.me/c/{str(chat_id)[4:]}"
                        )
                    )

                    bot.send_message(
                        message.chat.id,
                        "✅ Siz o‘yinga muvaffaqiyatli qo‘shildingiz!",
                        reply_markup=kb
                    )
                else:
                    bot.send_message(message.chat.id, "❌ Qo‘shilish mumkin emas.")
                return

            # Oddiy private start
            bot.send_message(
                message.chat.id,
                "👋 Salom!\n\n"
                "Guruhda o‘yin ochish: /game\n"
                "Guruhda o‘yinni boshlash: /start\n\n"
                "👤 /profile\n"
                "🛒 /shop\n"
                "🎭 /roles\n"
                "📘 /help"
            )
            return

        # GROUP START GAME
        if message.chat.type in ["group", "supergroup"]:
            game.start_game(bot, message)
        else:
            bot.send_message(message.chat.id, "❗ Bu komanda faqat guruhlarda ishlaydi.")


    # =========================
    # /game
    # =========================
    @bot.message_handler(commands=["game"])
    def cmd_game(message):
        ensure_user(message.from_user)

        if message.chat.type not in ["group", "supergroup"]:
            bot.send_message(message.chat.id, "❗ Bu komanda faqat guruhlarda ishlaydi.")
            return

        game.create_lobby(bot, message)


    # =========================
    # /stop
    # =========================
    @bot.message_handler(commands=["stop"])
    def cmd_stop(message):
        if message.chat.type not in ["group", "supergroup"]:
            bot.send_message(message.chat.id, "❗ Bu komanda faqat guruhlarda ishlaydi.")
            return

        game.stop_game(bot, message)


    # =========================
    # /leave
    # =========================
    @bot.message_handler(commands=["leave"])
    def cmd_leave(message):
        if message.chat.type not in ["group", "supergroup"]:
            bot.send_message(message.chat.id, "❗ Bu komanda faqat guruhlarda ishlaydi.")
            return

        game.leave_game(bot, message)


    # =========================
    # /status (Owner only)
    # =========================
    @bot.message_handler(commands=["status"])
    def cmd_status(message):
        if message.from_user.id != OWNER_ID:
            return

        total = total_users()
        bot.send_message(
            message.chat.id,
            f"📊 Botga kirgan foydalanuvchilar soni: {total}"
        )


    # =========================
    # /profile
    # =========================
    @bot.message_handler(commands=["profile"])
    def cmd_profile(message):
        ensure_user(message.from_user)

        if message.chat.type != "private":
            bot.send_message(message.chat.id, "❗ Profil faqat private chatda ko‘riladi.")
            return

        user = ensure_user(message.from_user)
        bot.send_message(
            message.chat.id,
            sp.profile_text(user),
            parse_mode="HTML"
        )


    # =========================
    # /shop
    # =========================
    @bot.message_handler(commands=["shop"])
    def cmd_shop(message):
        ensure_user(message.from_user)

        if message.chat.type != "private":
            bot.send_message(message.chat.id, "❗ Shop faqat private chatda ishlaydi.")
            return

        bot.send_message(
            message.chat.id,
            "🛒 Do‘kon",
            reply_markup=sp.shop_main_kb()
        )


    # =========================
    # /roles
    # =========================
    @bot.message_handler(commands=["roles"])
    def cmd_roles(message):
        ensure_user(message.from_user)

        if message.chat.type != "private":
            bot.send_message(message.chat.id, "❗ Rollar faqat private chatda ko‘riladi.")
            return

        bot.send_message(message.chat.id, ROLES_TEXT, parse_mode="HTML")


    # =========================
    # /help
    # =========================
    @bot.message_handler(commands=["help"])
    def cmd_help(message):
        ensure_user(message.from_user)

        if message.chat.type != "private":
            bot.send_message(message.chat.id, "❗ Help faqat private chatda ko‘riladi.")
            return

        bot.send_message(message.chat.id, HELP_TEXT, parse_mode="HTML")


    # =========================
    # CALLBACKS (SHOP)
    # =========================
    @bot.callback_query_handler(func=lambda call: True)
    def callbacks(call):
        ensure_user(call.from_user)
        data = call.data

        if data == "shop:items":
            bot.edit_message_text(
                "🛒 Do‘kon:",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=sp.items_kb()
            )

        elif data.startswith("shop:buy:"):
            key = data.split(":")[2]
            ok, msg = sp.buy_item(call.from_user.id, key)
            bot.answer_callback_query(call.id, msg, show_alert=True)

        elif data == "shop:exchange":
            bot.edit_message_text(
                "💱 Dollar → Olmos",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=sp.exchange_kb()
            )

        elif data.startswith("shop:exchange:"):
            _, _, dollar, diamond = data.split(":")
            ok, msg = sp.exchange_money(
                call.from_user.id,
                int(dollar),
                int(diamond)
            )
            bot.answer_callback_query(call.id, msg, show_alert=True)

        elif data == "shop:back":
            bot.edit_message_text(
                "🛒 Do‘kon",
                call.message.chat.id,
                call.message.message_id,
                reply_markup=sp.shop_main_kb()
            )

        bot.answer_callback_query(call.id)