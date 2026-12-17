import io
import logging
import os

import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("dastyare24")

BOT_TOKEN = os.environ.get("BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN")
FISH_API_KEY = os.environ.get("FISH_API_KEY")
FISH_VOICE_ID = os.environ.get("FISH_VOICE_ID")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! من دستیار ۲۴ هستم. یک متن بفرستید تا آن را به صدا تبدیل کنم."
    )


def synthesize(text: str) -> bytes:
    payload = {"text": text, "format": "mp3"}
    if FISH_VOICE_ID:
        payload["reference_id"] = FISH_VOICE_ID
    r = requests.post(
        "https://api.fish.audio/v1/tts",
        headers={"Authorization": f"Bearer {FISH_API_KEY}"},
        json=payload,
        timeout=120,
    )
    r.raise_for_status()
    return r.content


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not FISH_API_KEY:
        await update.message.reply_text(text)
        return
    try:
        audio = synthesize(text)
        await update.message.reply_voice(io.BytesIO(audio))
    except Exception:
        log.exception("TTS failed")
        await update.message.reply_text("خطا در تبدیل متن به صدا.")


def main():
    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN is not set. Add it to the Railway service variables."
        )
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.run_polling()


if __name__ == "__main__":
    main()
