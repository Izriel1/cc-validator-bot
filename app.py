import os
import logging
import requests
from datetime import datetime, timezone
from flask import Flask, request, jsonify

# ================= CONFIGURATION =================

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
PORT = int(os.getenv("PORT", "10000"))

if not BOT_TOKEN or not WEBHOOK_SECRET:
    raise RuntimeError("Missing Telegram bot environment settings.")

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CCValidator")

# Preferences (reset when the service restarts)
user_settings = {}

# ================= TELEGRAM FUNCTIONS =================

def telegram_request(method, payload):
    try:
        response = requests.post(
            f"{TELEGRAM_API}/{method}",
            json=payload,
            timeout=20
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        logger.exception("Telegram API request failed")
        return None


def send_message(chat_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }

    if keyboard:
        payload["reply_markup"] = keyboard

    return telegram_request("sendMessage", payload)


def answer_callback(callback_id):
    telegram_request("answerCallbackQuery", {
        "callback_query_id": callback_id
    })


def edit_message(chat_id, message_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": "HTML"
    }

    if keyboard:
        payload["reply_markup"] = keyboard

    return telegram_request("editMessageText", payload)


# ================= MENUS =================

def main_keyboard():
    return {
        "inline_keyboard": [
            [
                {"text": "📊 Dashboard", "callback_data": "dashboard"},
                {"text": "📡 Live Monitor", "callback_data": "monitor"}
            ],
            [
                {"text": "🧾 Activity", "callback_data": "activity"},
                {"text": "📈 Analytics", "callback_data": "analytics"}
            ],
            [
                {"text": "🔗 Payment Links", "callback_data": "payments"},
                {"text": "📶 NFC Centre", "callback_data": "nfc"}
            ],
            [
                {"text": "🔌 Provider Status", "callback_data": "providers"},
                {"text": "🔐 Security", "callback_data": "security"}
            ],
            [
                {"text": "🔔 Notifications", "callback_data": "notifications"},
                {"text": "⚙️ Bot Settings", "callback_data": "settings"}
            ],
            [
                {"text": "🔗 API & Webhooks", "callback_data": "api"},
                {"text": "📚 Documentation", "callback_data": "docs"}
            ],
            [
                {"text": "🧪 Test Records", "callback_data": "testrecords"},
                {"text": "🆘 Support", "callback_data": "support"}
            ],
            [
                {"text": "ℹ️ About", "callback_data": "about"}
            ]
        ]
    }


def back_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "⬅️ Main Dashboard", "callback_data": "home"}]
        ]
    }


def settings_keyboard(user_id):
    enabled = user_settings.get(user_id, True)
    label = "🟢 Notifications ON" if enabled else "🔴 Notifications OFF"

    return {
        "inline_keyboard": [
            [{"text": label, "callback_data": "toggle_notifications"}],
            [{"text": "⬅️ Main Dashboard", "callback_data": "home"}]
        ]
    }


# ================= DASHBOARD CONTENT =================

def dashboard_text():
    now = datetime.now(timezone.utc).strftime("%d %b %Y — %H:%M UTC")

    return (
        "📊 <b>CC VALIDATOR</b>\n"
        "<b>Control Dashboard</b>\n\n"
        "🟢 Bot status: Online\n"
        "🟢 Dashboard service: Running\n"
        "🟡 Website connection: Not connected\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<b>DEMO OVERVIEW</b>\n\n"
        "📌 Sample activity: 128\n"
        "🟢 Sample completed: 96\n"
        "🟡 Sample pending: 12\n"
        "🔴 Sample unsuccessful: 20\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🕒 Updated: {now}\n\n"
        "<i>Illustrative figures only; no live records.</i>"
    )


PAGES = {
    "monitor": (
        "📡 <b>LIVE MONITOR</b>\n\n"
        "🟢 Monitoring interface: Available\n"
        "🟢 Bot service: Online\n"
        "🟡 Website event feed: Not connected\n\n"
        "This page currently displays demo status. "
        "Real website updates require a backend connection."
    ),

    "activity": (
        "🧾 <b>ACTIVITY CENTRE</b>\n\n"
        "Recent activation activity:\n\n"
        "🟢 Dashboard service started\n"
        "🟢 Telegram connection available\n"
        "🟢 Notification module ready\n"
        "🟡 Website event integration pending\n\n"
        "<i>Sample activity only.</i>"
    ),

    "analytics": (
        "📈 <b>ANALYTICS</b>\n\n"
        "Sample activity: 128\n"
        "Sample completed: 96\n"
        "Sample pending: 12\n"
        "Sample unsuccessful: 20\n\n"
        "Sample completion rate: 75%\n\n"
        "<i>Illustrative figures only.</i>"
    ),

    "payments": (
        "🔗 <b>PAYMENT LINKS</b>\n\n"
        "Payment links section: Available\n"
        "Payment provider: Not connected\n"
        "Environment: Activation\n\n"
        "A legitimate payment-provider integration "
        "is required for real payment information."
    ),

    "nfc": (
        "📶 <b>NFC CENTRE</b>\n\n"
        "NFC information: Available\n"
        "Demo diagnostics: Available\n"
        "Connection status: Informational\n\n"
        "This section does not collect payment-card "
        "credentials or PIN information."
    ),

    "providers": (
        "🔌 <b>PROVIDER STATUS</b>\n\n"
        "Telegram API: 🟢 Connected\n"
        "Bot backend: 🟢 Running\n"
        "Website backend: 🟡 Not connected\n"
        "Payment provider: ⚪ Not connected\n"
        "External event feed: ⚪ Not connected"
    ),

    "security": (
        "🔐 <b>SECURITY CENTRE</b>\n\n"
        "Telegram connection: Active\n"
        "Webhook endpoint: Configured\n"
        "Environment variables: In use\n"
        "Demo mode: Active\n\n"
        "Never send passwords, OTPs, PINs, CVVs "
        "or private keys to the bot."
    ),

    "api": (
        "🔗 <b>API & WEBHOOKS</b>\n\n"
        "Telegram webhook: Available\n"
        "Bot API: Active\n"
        "Website integration: Pending\n"
        "External event feed: Not connected\n\n"
        "Real website events require an authenticated "
        "connection from the website backend."
    ),

    "docs": (
        "📚 <b>DOCUMENTATION</b>\n\n"
        "/start — Open dashboard\n"
        "/dashboard — Dashboard overview\n"
        "/status — Service status\n"
        "/activity — Recent demo activity\n"
        "/settings — Bot preferences\n"
        "/testrecords — Fictional expiry examples\n"
        "/help — Command guide"
    ),

    "support": (
        "🆘 <b>SUPPORT CENTRE</b>\n\n"
        "The support section is available.\n\n"
        "For assistance with the bot, contact "
        "your system administrator."
    ),

    "about": (
        "ℹ️ <b>ABOUT CC VALIDATOR</b>\n\n"
        "Telegram companion dashboard\n\n"
        "Version: 2.1\n"
        "Environment: Demonstration\n"
        "Service: Online\n"
        "Interface: Telegram"
    )
}


# ================= SAFE SAMPLE TEST RECORDS =================
# Fictional UI fixtures only. No payment-card data is stored.

SAMPLE_RECORDS = [
    {"id": "SAMPLE-001", "expiry": "01/2025"},
    {"id": "SAMPLE-002", "expiry": "06/2027"},
    {"id": "SAMPLE-003", "expiry": "11/2026"},
    {"id": "SAMPLE-004", "expiry": "03/2028"},
    {"id": "SAMPLE-005", "expiry": "09/2024"},
    {"id": "SAMPLE-006", "expiry": "12/2029"},
]


def sample_records_text():
    now = datetime.now(timezone.utc)

    lines = [
        "🧪 <b>FICTIONAL TEST RECORDS</b>",
        "\nThese are sample date fixtures only.",
        "No card numbers or CVVs are present or checked.",
        "━━━━━━━━━━━━━━━━━━"
    ]

    for record in SAMPLE_RECORDS:
        month_text, year_text = record["expiry"].split("/")
        expiry_month = int(month_text)
        expiry_year = int(year_text)

        expired = (expiry_year, expiry_month) < (now.year, now.month)
        status = "🔴 Expired (sample)" if expired else "🟢 Not expired (sample)"

        lines.append(
            f"\n<b>{record['id']}</b>\n"
            f"Expiry example: {record['expiry']}\n"
            f"Date status: {status}\n"
            "Card number: Not collected\n"
            "CVV: Not collected"
        )

    lines.append(
        "\n━━━━━━━━━━━━━━━━━━\n"
        "<i>Fictional demonstration data only.</i>"
    )

    return "\n".join(lines)


# ================= COMMAND HANDLERS =================

def handle_start(chat_id, user_id):
    user_settings.setdefault(user_id, True)

    text = (
        "👋 <b>Welcome to CC Validator</b>\n\n"
        "Your Telegram dashboard is ready.\n\n"
        "Monitor system information, explore activity, "
        "view analytics and manage your bot preferences.\n\n"
        "🟢 System: Online\n"
        "🟡 Environment: Activation\n\n"
        "Select a section below."
    )

    send_message(chat_id, text, main_keyboard())


def handle_status(chat_id):
    send_message(
        chat_id,
        "🟢 <b>SYSTEM STATUS</b>\n\n"
        "Telegram bot: Online\n"
        "Bot backend: Running\n"
        "Dashboard: Available\n"
        "Website connection: Not connected\n"
        "Payment integration: Not connected",
        back_keyboard()
    )


def handle_activity(chat_id):
    send_message(
        chat_id,
        PAGES["activity"],
        back_keyboard()
    )


def handle_settings(chat_id, user_id):
    enabled = user_settings.get(user_id, True)
    state = "Enabled" if enabled else "Disabled"

    send_message(
        chat_id,
        "⚙️ <b>BOT SETTINGS</b>\n\n"
        f"Notifications: {state}\n"
        "Environment: Demonstration\n\n"
        "Use the button below to change your notification preference.",
        settings_keyboard(user_id)
    )


def handle_testrecords(chat_id):
    send_message(
        chat_id,
        sample_records_text(),
        back_keyboard()
    )


def handle_help(chat_id):
    send_message(
        chat_id,
        "📚 <b>COMMAND GUIDE</b>\n\n"
        "/start — Open dashboard\n"
        "/dashboard — View overview\n"
        "/status — Check system status\n"
        "/activity — View activity\n"
        "/settings — Manage preferences\n"
        "/testrecords — Fictional expiry examples\n"
        "/help — Show this guide",
        back_keyboard()
    )


# ================= CALLBACK HANDLER =================

def handle_callback(callback):
    callback_id = callback.get("id")
    data = callback.get("data", "")
    message = callback.get("message", {})
    chat_id = message.get("chat", {}).get("id")
    message_id = message.get("message_id")
    user_id = callback.get("from", {}).get("id")

    answer_callback(callback_id)

    if not chat_id or not message_id:
        return

    if data == "home":
        edit_message(
            chat_id,
            message_id,
            "🏠 <b>CC VALIDATOR DASHBOARD</b>\n\nSelect a section.",
            main_keyboard()
        )
        return

    if data == "dashboard":
        edit_message(
            chat_id,
            message_id,
            dashboard_text(),
            back_keyboard()
        )
        return

    if data == "settings":
        enabled = user_settings.get(user_id, True)
        state = "Enabled" if enabled else "Disabled"

        edit_message(
            chat_id,
            message_id,
            "⚙️ <b>BOT SETTINGS</b>\n\n"
            f"Notifications: {state}\n"
            "Environment: Demonstration",
            settings_keyboard(user_id)
        )
        return

    if data == "notifications":
        enabled = user_settings.get(user_id, True)
        state = "Enabled" if enabled else "Disabled"

        edit_message(
            chat_id,
            message_id,
            "🔔 <b>NOTIFICATIONS</b>\n\n"
            f"Current preference: {state}",
            settings_keyboard(user_id)
        )
        return

    if data == "toggle_notifications":
        current = user_settings.get(user_id, True)
        user_settings[user_id] = not current

        state = "Enabled" if not current else "Disabled"

        edit_message(
            chat_id,
            message_id,
            "🔔 <b>NOTIFICATION PREFERENCE UPDATED</b>\n\n"
            f"Notifications: {state}",
            settings_keyboard(user_id)
        )
        return

    if data == "testrecords":
        edit_message(
            chat_id,
            message_id,
            sample_records_text(),
            back_keyboard()
        )
        return

    if data in PAGES:
        edit_message(
            chat_id,
            message_id,
            PAGES[data],
            back_keyboard()
        )
        return

    edit_message(
        chat_id,
        message_id,
        "Section unavailable.",
        back_keyboard()
    )


# ================= INCOMING TELEGRAM UPDATES =================

def process_update(data):
    if "callback_query" in data:
        handle_callback(data["callback_query"])
        return

    message = data.get("message")

    if not message:
        return

    chat_id = message.get("chat", {}).get("id")
    user_id = message.get("from", {}).get("id")
    text = message.get("text", "").strip()

    if not chat_id or not user_id:
        return

    command = text.split()[0].lower().split("@")[0] if text else ""

    if command == "/start":
        handle_start(chat_id, user_id)

    elif command == "/help":
        handle_help(chat_id)

    elif command == "/dashboard":
        send_message(chat_id, dashboard_text(), main_keyboard())

    elif command == "/status":
        handle_status(chat_id)

    elif command == "/activity":
        handle_activity(chat_id)

    elif command == "/settings":
        handle_settings(chat_id, user_id)

    elif command == "/testrecords":
        handle_testrecords(chat_id)

    else:
        send_message(
            chat_id,
            "I didn't recognise that command.\n\n"
            "Use /start to open your dashboard or /help "
            "to see the available commands.",
            main_keyboard()
        )


# ================= FLASK ROUTES =================

@app.route("/")
def home():
    return jsonify({
        "service": "CC Validator Telegram Bot",
        "status": "online",
        "version": "2.1"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


@app.route(f"/webhook/{WEBHOOK_SECRET}", methods=["POST"])
def telegram_webhook():
    try:
        data = request.get_json(silent=True)

        if not data:
            return jsonify({"ok": False, "error": "Invalid update"}), 400

        process_update(data)

        return jsonify({"ok": True})

    except Exception:
        logger.exception("Webhook processing failed")
        return jsonify({"ok": False}), 500


# ================= START =================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=PORT
    )
