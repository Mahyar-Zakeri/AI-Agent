import logging
import os
from typing import Optional

import requests
from fastapi import Depends
from sqlalchemy.orm import Session
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)

from crud.zoody import get_all_businesses
from database.postgres import get_db

# ---------- Config ----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("zoody-bot")

API_URL = os.getenv("API_URL", "http://localhost:8000")
BOT_TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_TOKEN_HERE")
HTTP_TIMEOUT = 15  # seconds


# ---------- UI ----------
def actions_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("list", callback_data="list"),
        InlineKeyboardButton("choose", callback_data="choose"),
        InlineKeyboardButton("remove", callback_data="remove"),
    ]])


# ---------- API helpers ----------

def api_get_businesses(db: Session = Depends(get_db)) -> list:
    logger.info("get all business called!")
    return get_all_businesses(db)


def api_get_accounts() -> list:
    r = requests.get(f"{API_URL}/get-all-accounts/", timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.json()


def choose_account_id_for_business(business_id: int) -> Optional[int]:
    accounts = api_get_accounts()
    for acc in accounts:
        try:
            if acc.get("enabled") and int(acc.get("business_id")) == int(business_id):
                return int(acc["id"])
        except Exception:
            continue
    return None


def api_send_message(account_id: int, question: str, sender: str) -> str:
    payload = {"account_id": account_id, "question": question, "sender": sender}
    r = requests.post(f"{API_URL}/send-message/", json=payload, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.text if r.text else "(empty reply)"


# ---------- Handlers ----------
async def start(update: Update, _: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome! Use the buttons below.",
        reply_markup=actions_keyboard()
    )


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    ud = context.user_data
    ud.setdefault("biz_mem", {})
    ud.setdefault("awaiting_choose_id", False)
    ud.setdefault("awaiting_remove_id", False)
    ud.setdefault("selected_business_id", None)
    ud.setdefault("selected_account_id", None)

    if q.data == "list":
        try:
            businesses = api_get_businesses()
        except Exception:
            await q.edit_message_text("Error fetching businesses.", reply_markup=actions_keyboard())
            return

        if not businesses:
            await q.edit_message_text("No businesses found.", reply_markup=actions_keyboard())
            return

        ud["biz_mem"] = {str(b["id"]): b for b in businesses}

        lines = ["Businesses:"]
        for b in businesses:
            lines.append(f"- {b['name']} | ID: {b['id']}")
        lines.append("\nFor choose/remove: press the button, then send the ID.")

        await q.edit_message_text("\n".join(lines), reply_markup=actions_keyboard())
        return

    if q.data == "choose":
        ud["awaiting_choose_id"] = True
        ud["awaiting_remove_id"] = False
        await q.edit_message_text("Send the Business ID to choose.", reply_markup=actions_keyboard())
        return

    if q.data == "remove":
        ud["awaiting_remove_id"] = True
        ud["awaiting_choose_id"] = False
        await q.edit_message_text("Send the Business ID to remove (bot list only).", reply_markup=actions_keyboard())
        return


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ud = context.user_data
    text = (update.message.text or "").strip()

    ud.setdefault("biz_mem", {})
    ud.setdefault("awaiting_choose_id", False)
    ud.setdefault("awaiting_remove_id", False)
    ud.setdefault("selected_business_id", None)
    ud.setdefault("selected_account_id", None)

    # choose flow
    if ud.get("awaiting_choose_id"):
        if not ud["biz_mem"]:
            await update.message.reply_text("Press 'list' first.", reply_markup=actions_keyboard())
            ud["awaiting_choose_id"] = False
            return

        b = ud["biz_mem"].get(text)
        ud["awaiting_choose_id"] = False

        if not b:
            await update.message.reply_text("ID not found in current list. Press 'list' and try again.",
                                            reply_markup=actions_keyboard())
            return

        business_id = int(b["id"])
        try:
            account_id = choose_account_id_for_business(business_id)
        except Exception:
            await update.message.reply_text("Error looking up account for this business.",
                                            reply_markup=actions_keyboard())
            return

        if account_id is None:
            await update.message.reply_text("No enabled account found for this business.",
                                            reply_markup=actions_keyboard())
            return

        ud["selected_business_id"] = business_id
        ud["selected_account_id"] = account_id

        await update.message.reply_text(
            f"Selected business #{business_id}. Using account #{account_id}. You can chat now.",
            reply_markup=actions_keyboard()
        )
        return

    if ud.get("awaiting_remove_id"):
        if not ud["biz_mem"]:
            await update.message.reply_text("Press 'list' first.", reply_markup=actions_keyboard())
            ud["awaiting_remove_id"] = False
            return

        removed = ud["biz_mem"].pop(text, None)
        ud["awaiting_remove_id"] = False

        if removed and ud.get("selected_business_id") == int(removed["id"]):
            ud["selected_business_id"] = None
            ud["selected_account_id"] = None

        msg = "Removed from bot list." if removed else "ID not found in current bot list."
        await update.message.reply_text(msg, reply_markup=actions_keyboard())
        return

    if not ud.get("selected_account_id"):
        await update.message.reply_text("No business selected. Press 'choose' then send a Business ID.",
                                        reply_markup=actions_keyboard())
        return

    sender = f"telegram:{update.effective_user.username or update.effective_user.id}"

    try:
        reply_text = api_send_message(
            account_id=int(ud["selected_account_id"]),
            question=text,
            sender=sender
        )
    except Exception:
        await update.message.reply_text("AI service error. Please try again.",
                                        reply_markup=actions_keyboard())
        return

    await update.message.reply_text(reply_text, reply_markup=actions_keyboard())


def main():
    logger.info("telegram bot is running!")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.run_polling()
    logger.info("telegram bot lunched !")




