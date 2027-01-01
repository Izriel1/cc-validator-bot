
import os
import logging
import requests
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ---------------- CONFIGURATION ----------------

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-this-secret")
PORT = int(os.getenv("PORT", "10000"))

if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is missing.")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

telegram_app = Application.builder().token(BOT_TOKEN).build()

# Demo-only preferences and activity
user_settings = {}
demo_activity = [
    "Dashboard service initialized",
    "Demo monitoring service is running",
    "Notification system is available",
]

# ---------------- MAIN MENU ----------------

def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("📊 Dashboard", callback_data="dashboard"),
            InlineKeyboardButton("📡 Live Monitor", callback_data="monitor"),
        ],
        [
            InlineKeyboardButton("🧾 Transactions", callback_data="transactions"),
            InlineKeyboardButton("📈 Analytics", callback_data="analytics"),
        ],
        [
            InlineKeyboardButton("💳 Payment Links", callback_data="payments"),
            InlineKeyboardButton("📶 NFC Centre", callback_data="nfc"),
        ],
        [
            InlineKeyboardButton("🔌 Provider Status", callback_data="providers"),
            InlineKeyboardButton("🔐 Security", callback_data="security"),
        ],
        [
            InlineKeyboardButton("🔔 Notifications", callback_data="notifications"),
            InlineKeyboardButton("⚙️ Bot Settings", callback_data="settings"),
        ],
        [
            InlineKeyboardButton("🔗 API & Webhooks", callback_data="api"),
            InlineKeyboardButton("📚 Documentation", callback_data="docs"),
        ],
        [
            InlineKeyboardButton("🆘 Support", callback_data="support"),
            InlineKeyboardButton("ℹ️ About", callback_data="about"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def dashboard_text():
    now = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    return (
        "📊 *CC VALIDATOR — DEMO DASHBOARD*\n\n"
        "🟢 Bot status: Online\n"
        "🟢 Demo monitoring: Active\n"
        "🟡 Payment provider: Demo mode\n"
        "🟡 Transaction feed: Simulated\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "*DEMO ACTIVITY SUMMARY*\n"
        "• Sample transactions: 128\n"
        "• Sample successful events: 96\n"
        "• Sample pending events: 12\n"
        "• Sample failed events: 20\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🕒 Updated: {now}\n\n"
        "_Demo figures only — not live payment records._"
    )


# ---------------- COMMANDS ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_settings.setdefault(user.id, {"notifications": True})

    message = (
        "👋 *Welcome to CC Validator*\n\n"
        "Your Telegram control centre for the demo dashboard.\n\n"
        "Monitor sample activity, view system information "
        "and manage your bot notification preferences.\n\n"
        "🟢 System: Online\n"
        "🟡 Mode: Demonstration\n\n"
        "Select an option below."
    )

    await update.message.reply_text(
        message,
        reply_markup=main_menu(),
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*Available Commands*\n\n"
        "/start — Open dashboard\n"
        "/dashboard — View overview\n"
        "/status — Check bot status\n"
        "/activity — View demo activity\n"
        "/settings — Bot preferences\n"
        "/help — Help information",
        parse_mode="Markdown",
    )


async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        dashboard_text(),
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🟢 *SYSTEM STATUS*\n\n"
        "Telegram bot: Online\n"
        "Webhook service: Available\n"
        "Demo dashboard: Active\n"
        "Payment integration: Not connected\n"
        "Data mode: Simulated",
        parse_mode="Markdown",
    )


async def activity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lines = "\n".join(f"• {item}" for item in demo_activity[-10:])
    await update.message.reply_text(
        "📡 *RECENT DEMO ACTIVITY*\n\n" + lines,
        parse_mode="Markdown",
    )


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_settings(update.effective_chat.id, context)


# ---------------- SETTINGS ----------------

async def show_settings(chat_id, context):
    enabled = user_settings.get(chat_id, {}).get("notifications", True)
    state = "🟢 Enabled" if enabled else "🔴 Disabled"

    keyboard = [
        [InlineKeyboardButton(
            f"Notifications: {state}",
            callback_data="toggle_notifications"
        )],
        [InlineKeyboardButton("⬅️ Main Menu", callback_data="home")],
    ]

    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            "⚙️ *BOT SETTINGS*\n\n"
            f"Notifications: {state}\n"
            "Mode: Demonstration\n\n"
            "Manage your Telegram bot preferences here."
        ),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ---------------- BUTTON HANDLER ----------------

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    choice = query.data

    pages = {
        "dashboard": dashboard_text(),

        "monitor": (
            "📡 *LIVE MONITOR — DEMO*\n\n"
            "🟢 Monitoring service: Active\n"
            "🟢 Event listener: Available\n"
            "🟡 Incoming events: Simulated\n\n"
            "The monitor displays sample system activity. "
            "Real website events require a connected backend."
        ),

        "transactions": (
            "🧾 *TRANSACTION CENTRE — DEMO*\n\n"
            "Sample records: 128\n"
            "Successful: 96\n"
            "Pending: 12\n"
            "Failed: 20\n\n"
            "_These are example figures, not actual transactions._"
        ),

        "analytics": (
            "📈 *ANALYTICS — DEMO*\n\n"
            "Sample activity: 128 events\n"
            "Sample success rate: 75%\n"
            "Sample pending rate: 9.4%\n"
            "Sample failure rate: 15.6%\n\n"
            "_Illustrative analytics only._"
        ),

        "payments": (
            "🔗 *PAYMENT LINKS*\n\n"
            "Demo payment-link interface: Available\n"
            "Live payment provider: Not connected\n\n"
            "Connect a legitimate payment provider "
            "before displaying or managing real payment links."
        ),

        "nfc": (
            "📶 *NFC CENTRE*\n\n"
            "NFC information centre: Available\n"
            "Demo diagnostics: Available\n\n"
            "This section does not read or collect payment-card "
            "numbers, PINs, CVVs or other payment credentials."
        ),

        "providers": (
            "🔌 *PROVIDER STATUS*\n\n"
            "Telegram API: 🟢 Connected\n"
            "Dashboard backend: 🟡 Demo mode\n"
            "Payment provider: ⚪ Not connected\n"
            "External event feed: ⚪ Not connected"
        ),

        "security": (
            "🔐 *SECURITY CENTRE*\n\n"
            "Bot webhook: Configured\n"
            "Sensitive data collection: Disabled\n"
            "Demo mode: Active\n\n"
            "Never send passwords, OTPs, PINs, CVVs "
            "or private keys to this bot."
        ),

        "api": (
            "🔗 *API & WEBHOOKS*\n\n"
            "Telegram webhook: Available\n"
            "Demo API: Active\n"
            "Website event integration: Not connected\n\n"
            "A real website event feed requires an authenticated "
            "backend-to-bot integration."
        ),

        "docs": (
            "📚 *DOCUMENTATION*\n\n"
            "Use /start to open the dashboard.\n"
            "Use /status to check system availability.\n"
            "Use /activity to view sample activity.\n"
            "Use /settings to manage notifications."
        ),

        "support": (
            "🆘 *SUPPORT CENTRE*\n\n"
            "The demo support section is available.\n"
            "Contact your system administrator for assistance."
        ),

        "about": (
            "ℹ️ *ABOUT CC VALIDATOR*\n\n"
            "A Telegram companion dashboard demonstration.\n\n"
            "Version: 1.0\n"
            "Environment: Demo\n"
            "Status: Online"
        ),
    }

    if choice == "home":
        await query.edit_message_text(
            "🏠 *MAIN DASHBOARD*\n\nSelect a section below.",
            parse_mode="Markdown",
            reply_markup=main_menu(),
        )
        return

    if choice == "settings":
        enabled = user_settings.get(user_id, {}).get("notifications", True)
        state = "🟢 Enabled" if enabled else "🔴 Disabled"
        keyboard = [
            [InlineKeyboardButton(
                f"Notifications: {state}",
                callback_data="toggle_notifications"
            )],
            [InlineKeyboardButton("⬅️ Main Menu", callback_data="home")],
        ]
        await query.edit_message_text(
            "⚙️ *BOT SETTINGS*\n\n"
            f"Notifications: {state}\n"
            "Mode: Demonstration",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    if choice == "notifications":
        enabled = user_settings.get(user_id, {}).get("notifications", True)
        state = "Enabled" if enabled else "Disabled"
        keyboard = [
            [InlineKeyboardButton(
                f"Notifications: {state}",
                callback_data="toggle_notifications"
            )],
            [InlineKeyboardButton("⬅️ Main Menu", callback_data="home")],
        ]
        await query.edit_message_text(
            "🔔 *NOTIFICATION PREFERENCES*\n\n"
            f"Current setting: {state}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return

    if choice == "toggle_notifications":
        current = user_settings.get(user_id, {}).get("notifications", True)
        user_settings[user_id] = {"notifications": not current}
        enabled = user_settings[user_id]["notifications"]
        state = "Enabled" if enabled else "Disabled"

        await query.edit_message_text(
            f"🔔 *Notifications {state}*\n\n"
            "Your preference has been updated.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Main Menu", callback_data="home")]
            ]),
        )
        return

    text = pages.get(choice, "Section unavailable.")
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Main Menu", callback_data="home")]
        ]),
    )


# ---------------- TELEGRAM WEBHOOK ----------------

async def process_update(data):
    await telegram_app.initialize()
    try:
        update = Update.de_json(data, telegram_app.bot)
        await telegram_app.process_update(update)
    finally:
        await telegram_app.shutdown()


@app.route("/")
def home():
    return jsonify({
        "service": "CC Validator Telegram Bot",
        "status": "online",
        "mode": "demo",
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route(f"/webhook/{WEBHOOK_SECRET}", methods=["POST"])
def telegram_webhook():
    try:
        data = request.get_json(force=True)
        import asyncio
        asyncio.run(process_update(data))
        return jsonify({"ok": True})
    except Exception:
        logger.exception("Telegram webhook error")
        return jsonify({"ok": False}), 500


# ---------------- REGISTER HANDLERS ----------------

telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(CommandHandler("help", help_command))
telegram_app.add_handler(CommandHandler("dashboard", dashboard))
telegram_app.add_handler(CommandHandler("status", status))
telegram_app.add_handler(CommandHandler("activity", activity))
telegram_app.add_handler(CommandHandler("settings", settings_command))
telegram_app.add_handler(CallbackQueryHandler(button_handler))


# ---------------- START SERVER ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
