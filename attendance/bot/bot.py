import os
import django
from dotenv import load_dotenv

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from telegram.ext import Application, CommandHandler, CallbackQueryHandler

from .commands import start
from .handlers import attendance_callback
from .config import BOT_TOKEN


def run_bot():
    print("BOT STARTING...")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(attendance_callback))

    app.run_polling()