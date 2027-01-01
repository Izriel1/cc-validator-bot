
import logging
import os
import re
from datetime import date
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)
from flask import Flask, request, abort

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
PUBLIC_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
PORT = int(os.environ.get("PORT", "10000"))

app = Flask(__name__)
bot_app = Application.builder().token(TOKEN).build()

WELCOME = (
    "💳 CC VALIDATOR\n"
    "━━━━━━━━━━━━━━━━━━\n"
    "Welcome to your card information utility.\n\n"
    "Available tools include expiry-date validation, "
    "card-network education, payment calculations and account utilities.\n\n"
    "⚠️ This bot does not test live cards, CVVs, "
    "payment authorisations or card balances."
)

def menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📅 Expiry Check", callback_data="expiry"),
            InlineKeyboardButton("📚 Help", callback_data="help")
        ],
        [
            InlineKeyboardButton("💳 Card Information", callback_data="cardinfo"),
            InlineKeyboardButton("⚙️ Settings", callback_data="settings")
        ],
        [
            InlineKeyboardButton("📡 Service Status", callback_data="status")
        ]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["awaiting_expiry"] = False
    await update.message.reply_text(WELCOME, reply_markup=menu())

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 HELP CENTRE\n\n"
        "Use /expiry to check an expiry date.\n"
        "Use /validate for expiry-date validation.\n"
        "Use /cardtype for card-network information.\n"
        "Use /bininfo for general BIN education.\n"
        "Use /calculator for payment calculations.\n"
        "Use /api for integration information.\n\n"
        "Never send full card numbers, CVVs, PINs, OTPs "
        "or banking passwords."
    )

async def expiry_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["awaiting_expiry"] = True
    await update.message.reply_text(
        "📅 EXPIRY DATE VALIDATOR\n\n"
        "Enter the expiry date in MM/YY format.\n"
        "Example: 08/28\n\n"
        "Do not enter any card number or security code."
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_expiry"):
        await update.message.reply_text(
            "Please select an option using /start."
        )
        return

    value = update.message.text.strip()
    context.user_data["awaiting_expiry"] = False

    match = re.fullmatch(r"(0[1-9]|1[0-2])/(\d{2}|\d{4})", value)

    if not match:
        await update.message.reply_text(
            "❌ Invalid expiry-date format.\n"
            "Use MM/YY, for example 08/28."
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
        result = "❌ This expiry date is in the past."
    else:
        result = "✅ This expiry date has not passed."

    await update.message.reply_text(
        result + "\n\n"
        "This checks the date only. It does not verify "
        "a card, account, balance or payment capability.",
        reply_markup=menu()
    )

async def bininfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔎 BIN INFORMATION\n\n"
        "A Bank Identification Number (BIN), also called an "
        "Issuer Identification Number (IIN), identifies the "
        "issuing institution and card network.\n\n"
        "This bot provides general educational information only. "
        "It does not accept card numbers or perform live BIN lookups."
    )

async def cardtype(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💳 CARD NETWORK GUIDE\n\n"
        "Visa — Commonly begins with 4.\n"
        "Mastercard — Commonly uses 51–55 or 2221–2720 ranges.\n"
        "American Express — Commonly begins with 34 or 37.\n"
        "Discover — Uses several assigned number ranges.\n\n"
        "These are general educational examples, not a card validation service."
    )

async def issuer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🏦 ISSUER INFORMATION\n\n"
        "Card issuers are banks or financial institutions "
        "that provide payment cards to customers.\n\n"
        "This service does not identify an issuer from submitted card details."
    )

async def country(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌍 COUNTRY INFORMATION\n\n"
        "Card issuing countries are generally associated with "
        "issuer identification data. This bot does not collect "
        "card numbers or perform individual card lookups."
    )

async def luhn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔐 CHECKSUM INFORMATION\n\n"
        "The Luhn algorithm is a mathematical checksum used "
        "in some payment-card numbering systems.\n\n"
        "For safety, this bot does not accept or validate full card numbers."
    )

async def format_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 FORMAT GUIDE\n\n"
        "Expiry date: MM/YY or MM/YYYY.\n"
        "Month: 01–12.\n"
        "Year: Must not be in the past.\n\n"
        "Only expiry-date formatting is checked by this bot."
    )

async def calculator(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🧮 PAYMENT CALCULATOR\n\n"
        "Use your bank or payment provider's official calculator "
        "for transaction totals and applicable charges.\n\n"
        "This bot does not process payments or access card accounts."
    )

async def fees(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💰 FEE INFORMATION\n\n"
        "Payment fees depend on the provider, currency, "
        "transaction type and destination.\n\n"
        "Check your payment provider's official fee schedule "
        "for accurate rates."
    )

async def currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 CURRENCY INFORMATION\n\n"
        "Supported currency information depends on your "
        "payment provider. Check its official exchange-rate source "
        "for current rates."
    )

async def amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📊 AMOUNT INFORMATION\n\n"
        "This bot does not retrieve card balances or private "
        "transaction amounts. Use your bank's official application "
        "for account information."
    )

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📜 ACTIVITY HISTORY\n\n"
        "This version does not maintain a persistent transaction "
        "or card-validation history."
    )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    username = f"@{user.username}" if user.username else "Not set"
    await update.message.reply_text(
        "👤 USER PROFILE\n\n"
        f"Name: {user.first_name}\n"
        f"Username: {username}\n"
        "Account type: Standard\n"
        "Service: CC Validator"
    )

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💳 SERVICE BALANCE\n\n"
        "No wallet or service-credit balance is configured "
        "in this version. This bot cannot access bank or card balances."
    )

async def plans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📦 SERVICE PLANS\n\n"
        "Current version: Standard\n"
        "Expiry-date validation: Available\n"
        "Educational card information: Available\n"
        "Payment processing: Not available"
    )

async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚙️ SETTINGS\n\n"
        "Language: English\n"
        "Notifications: Telegram default\n"
        "Privacy: Do not submit card credentials.\n\n"
        "Additional account preferences are not yet configured."
    )

async def security(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔐 SECURITY CENTRE\n\n"
        "Never share your full card number, CVV, PIN, OTP, "
        "password or recovery credentials.\n\n"
        "This bot does not request or store payment credentials."
    )

async def api(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛠 API INFORMATION\n\n"
        "The current version runs as a Telegram bot using "
        "a Flask webhook and Python Telegram Bot.\n\n"
        "No public card-validation API is provided."
    )

async def docs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📚 TECHNICAL DOCUMENTATION\n\n"
        "Runtime: Python\n"
        "Bot framework: python-telegram-bot\n"
        "Web framework: Flask\n"
        "Hosting: Render\n"
        "Integration: Telegram webhook\n\n"
        "Use /help for available user commands."
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📡 SERVICE STATUS\n\n"
        "Bot application: Online\n"
        "Expiry-date utility: Available\n"
        "Educational information: Available\n"
        "Payment processing: Not enabled"
    )

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🆘 SUPPORT\n\n"
        "For assistance, contact the bot administrator "
        "through the official support channel."
    )

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💳 ABOUT CC VALIDATOR\n\n"
        "CC Validator is an educational utility for expiry-date "
        "format checks and general payment-card information.\n\n"
        "It does not verify live cards or process payments."
    )

async def terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📄 TERMS OF USE\n\n"
        "Use this bot only for lawful educational purposes.\n"
        "Do not submit payment credentials or personal financial data.\n"
        "No live card verification or payment processing is provided."
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "expiry":
        context.user_data["awaiting_expiry"] = True
        await query.message.reply_text(
            "Enter expiry date as MM/YY. Example: 08/28."
        )
    elif query.data == "help":
        await query.message.reply_text(
            "Use /help for instructions. Never send card details."
        )
    elif query.data == "cardinfo":
        await cardtype(update, context)
    elif query.data == "settings":
        await settings(update, context)
    elif query.data == "status":
        await status(update, context)

async def reject_non_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(
            "Please use text commands only. Do not send card images or credentials."
        )

# Register command handlers
handlers = {
    "start": start,
    "help": help_cmd,
    "validate": expiry_cmd,
    "expiry": expiry_cmd,
    "bininfo": bininfo,
    "cardtype": cardtype,
    "issuer": issuer,
    "country": country,
    "luhn": luhn,
    "format": format_cmd,
    "calculator": calculator,
    "fees": fees,
    "currency": currency,
    "amount": amount,
    "history": history,
    "profile": profile,
    "balance": balance,
    "plans": plans,
    "settings": settings,
    "security": security,
    "api": api,
    "docs": docs,
    "status": status,
    "support": support,
    "about": about,
    "terms": terms,
}

for command, handler in handlers.items():
    bot_app.add_handler(CommandHandler(command, handler))

bot_app.add_handler(CallbackQueryHandler(buttons))
bot_app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
)
bot_app.add_handler(
    MessageHandler(~filters.TEXT, reject_non_text)
)

@app.get("/")
def health():
    return "CC Validator bot is running.", 200

@app.post("/webhook/" + WEBHOOK_SECRET)
def webhook():
    if request.headers.get("content-type", "").split(";")[0] != "application/json":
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
        await bot_app.bot.set_webhook(
            f"{PUBLIC_URL}/webhook/{WEBHOOK_SECRET}"
        )

    asyncio.run(setup())
    app.run(host="0.0.0.0", port=PORT)
