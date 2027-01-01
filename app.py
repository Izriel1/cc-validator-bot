import logging
import os
from datetime import date
from flask import Flask, request, abort
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(level=logging.INFO)
# Avoid logging message contents: users should never send card numbers or CVVs.
logging.getLogger("httpx").setLevel(logging.WARNING)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
PUBLIC_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
PORT = int(os.environ.get("PORT", "10000"))

app = Flask(__name__)
bot_app = Application.builder().token(TOKEN).build()

WELCOME = (
    "Welcome to CC Validator.\n\n"
    "This bot provides expiry-date checks only. It does not accept or test "
    "card numbers, CVVs, or live payment credentials."
)

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Check expiry date", callback_data="expiry")],
        [InlineKeyboardButton("Help & safety", callback_data="help")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, reply_markup=menu())

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Send an expiry date in MM/YY format (for example, 08/28).\n\n"
        "Do not send a card number, CVV, PIN, OTP, or banking password. "
        "This tool only checks whether the entered month/year is in the future."
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "expiry":
        context.user_data["awaiting_expiry"] = True
        await query.message.reply_text(
            "Enter the expiry date as MM/YY (example: 08/28). "
            "Do not enter any card number or security code."
        )
    elif query.data == "help":
        await query.message.reply_text(
            "Expiry-only checker. No card numbers or CVVs are accepted or stored. "
            "Use /start to return to the menu."
        )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_expiry"):
        await update.message.reply_text("Choose an option from /start.")
        return

    value = update.message.text.strip()
    context.user_data["awaiting_expiry"] = False

    # Strictly accept only MM/YY or MM/YYYY.
    import re
    match = re.fullmatch(r"(0[1-9]|1[0-2])/(\d{2}|\d{4})", value)
    if not match:
        await update.message.reply_text(
            "Invalid format. Please use MM/YY, for example 08/28. "
            "Do not send card details."
        )
        return

    month = int(match.group(1))
    year_text = match.group(2)
    year = int(year_text)
    if len(year_text) == 2:
        year += 2000

    today = date.today()
    expired = (year, month) < (today.year, today.month)
    if expired:
        result = f"That expiry date ({month:02d}/{year}) is in the past."
    else:
        result = f"That expiry date ({month:02d}/{year}) has not passed."

    await update.message.reply_text(
        result + "\n\nThis does not verify a card, account, balance, or ability to make payments.",
        reply_markup=menu()
    )

async def reject_non_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(
            "Please use the expiry-date option only. Do not send card images, numbers, or CVVs."
        )

bot_app.add_handler(CommandHandler("start", start))
bot_app.add_handler(CommandHandler("help", help_cmd))
bot_app.add_handler(CallbackQueryHandler(buttons))
bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
bot_app.add_handler(MessageHandler(~filters.TEXT, reject_non_text))

@app.get("/")
def health():
    return "CC Validator bot is running.", 200

@app.post("/webhook/" + WEBHOOK_SECRET)
def webhook():
    if request.headers.get("content-type") != "application/json":
        abort(403)
    update = Update.de_json(request.get_json(force=True), bot_app.bot)
    import asyncio

    async def process():
        await bot_app.initialize()
        try:
            await bot_app.process_update(update)
        finally:
            await bot_app.shutdown()

    asyncio.run(process())
    return "ok", 200

if __name__ == "__main__":
    import asyncio
    async def setup():
        await bot_app.initialize()
        await bot_app.start()
        await bot_app.bot.set_webhook(f"{PUBLIC_URL}/webhook/{WEBHOOK_SECRET}")
    asyncio.run(setup())
    app.run(host="0.0.0.0", port=PORT)
