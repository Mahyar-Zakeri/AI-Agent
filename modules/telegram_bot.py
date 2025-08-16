import logging
import os

import dotenv
import requests
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

dotenv.load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("zoody-bot")

API_URL = os.getenv("API_URL", "http://localhost:8000")
BOT_TOKEN = os.getenv("BOT_TOKEN", "PUT_YOUR_TOKEN_HERE")
HTTP_TIMEOUT = 15

BTN_LIST = "نمایش حساب‌ها"
BTN_CHOOSE = "انتخاب حساب"
BTN_BACK = "بازگشت به انتخاب حساب"

WELCOME_TEXT = "سلام! من دستیار هوش مصنوعی «Zoody» هستم. چطور می‌تونم کمکتون کنم؟"


def main_menu() -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(BTN_LIST), KeyboardButton(BTN_CHOOSE)],
        [KeyboardButton(BTN_BACK)],
    ]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


def api_get_accounts() -> list:
    r = requests.get(f"{API_URL}/get-all-accounts/", timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.json()


def api_send_message(account_id: int, question: str, sender: str) -> str:
    payload = {"account_id": account_id, "question": question, "sender": sender}
    r = requests.post(f"{API_URL}/send-message/", json=payload, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.text if r.text else "(empty reply)"


def init_state(ud: dict):
    ud.setdefault("acct_mem", {})
    ud.setdefault("loaded_once", False)
    ud.setdefault("await_choose", False)
    ud.setdefault("selected_account_id", None)
    ud.setdefault("selected_account_name", None)


def reset_all(ud: dict):
    ud.clear()
    init_state(ud)


def clear_selection(ud: dict):
    ud["selected_account_id"] = None
    ud["selected_account_name"] = None
    ud["await_choose"] = False


def ensure_loaded_accounts(ud: dict):
    if not ud.get("loaded_once"):
        accounts = api_get_accounts()
        ud["acct_mem"] = {str(a["id"]): a for a in accounts}
        ud["loaded_once"] = True


async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str = ""):
    ud = context.user_data
    init_state(ud)

    if not ud["acct_mem"]:
        try:
            ensure_loaded_accounts(ud)
        except Exception as e:
            logger.error(e)
            await update.message.reply_text("خطا در دریافت فهرست حساب‌ها.", reply_markup=main_menu())
            return

    lines = [prefix + "فهرست حساب‌ها:" if prefix else "فهرست حساب‌ها:"]
    for a in ud["acct_mem"].values():
        lines.append(f"• {a['name']} | شناسه: {a['id']}")
    lines.append("\nبرای انتخاب، «انتخاب حساب» را بزنید و شناسه حساب را بفرستید.")
    await update.message.reply_text("\n".join(lines), reply_markup=main_menu())


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reset_all(context.user_data)
    await update.message.reply_text(WELCOME_TEXT, reply_markup=main_menu())


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ud = context.user_data
    init_state(ud)
    text = (update.message.text or "").strip()

    if text == BTN_LIST:
        await show_list(update, context)
        return

    if text == BTN_CHOOSE:
        ud["await_choose"] = True
        await update.message.reply_text("لطفاً «شناسه حساب» موردنظر را ارسال کنید.", reply_markup=main_menu())
        return

    if text == BTN_BACK:
        clear_selection(ud)
        await show_list(update, context, prefix="از چت خارج شدی.\n")
        return

    if ud.get("await_choose"):
        if not ud["acct_mem"]:
            try:
                ensure_loaded_accounts(ud)
            except Exception:
                await update.message.reply_text("ابتدا «نمایش حساب‌ها» را بزنید.", reply_markup=main_menu())
                ud["await_choose"] = False
                return

        acc = ud["acct_mem"].get(text)
        ud["await_choose"] = False

        if not acc:
            await update.message.reply_text("این شناسه در لیست فعلی وجود ندارد. «نمایش حساب‌ها» را بزنید.",
                                            reply_markup=main_menu())
            return

        ud["selected_account_id"] = int(acc["id"])
        ud["selected_account_name"] = acc.get("name") or f"اکانت #{acc['id']}"

        await update.message.reply_text(
            f"من دستیار هوش مصنوعی «{ud['selected_account_name']}» هستم؛ اینجام که به سوالات شما پاسخ بدم.",
            reply_markup=main_menu()
        )
        return

    if not ud.get("selected_account_id"):
        await update.message.reply_text("هنوز حسابی انتخاب نکرده‌اید. «انتخاب حساب» را بزنید و شناسه را بفرستید.",
                                        reply_markup=main_menu())
        return

    sender = f"telegram:{update.effective_user.username or update.effective_user.id}"

    try:
        reply_text = api_send_message(
            account_id=int(ud["selected_account_id"]),
            question=text,
            sender=sender
        )
    except Exception:
        await update.message.reply_text("خطای سرویس هوش مصنوعی. لطفاً دوباره تلاش کنید.", reply_markup=main_menu())
        return

    await update.message.reply_text(reply_text, reply_markup=main_menu())


def main():
    logger.info("Telegram bot is starting…")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
    app.run_polling()


if __name__ == "__main__":
    main()
