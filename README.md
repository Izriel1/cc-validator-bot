# CC Validator Telegram Bot (expiry-only)

This is a small Telegram bot deployed as a Python web service on Render.

## Safety and scope
- It checks only whether an expiry date in `MM/YY` or `MM/YYYY` format is in the past.
- It does not accept, validate, store, or test card numbers, CVVs, PINs, OTPs, or payment credentials.
- It does not connect to payment gateways or determine whether a card is active or has funds.
- Never send sensitive payment information to a Telegram bot.

## Deploy on Render
1. Create a GitHub repository and upload all files in this folder.
2. In Render, choose **New + → Blueprint** and connect that repository.
3. Render reads `render.yaml`. Create the service.
4. In the Render service's Environment settings, add:
   - `TELEGRAM_BOT_TOKEN`: the token from BotFather.
   - `WEBHOOK_SECRET`: a long random string (letters/numbers; do not share it).
   - `RENDER_EXTERNAL_URL`: your exact Render service URL, e.g. `https://cc-validator-bot.onrender.com`.
5. Deploy/redeploy the service. Check that opening the Render URL shows `CC Validator bot is running.`
6. Set the Telegram webhook once after deployment. Open this URL in a browser, replacing placeholders:
   `https://api.telegram.org/botYOUR_TOKEN/setWebhook?url=https://YOUR-RENDER-URL/webhook/YOUR_WEBHOOK_SECRET`
   Keep the token private. Do not paste that URL into public chats or screenshots.
7. Open your Telegram bot and send `/start`.

## Local testing
Use Python 3.11+:
```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```
Set environment variables from `.env.example` in your shell or hosting environment, then run:
```bash
python app.py
```
For local testing, expose the local server through a secure HTTPS tunnel and set the webhook URL accordingly. Do not commit `.env` or share your bot token.

## Important
The `render.yaml` blueprint provisions the web service and environment variable placeholders. You must still create the bot with BotFather and configure the token and exact Render URL. Telegram does not create a bot from pasted instructions alone.
