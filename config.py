import os
from dotenv import load_dotenv

load_dotenv()

API_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')  # Токен из .env файла
CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')      # Ваш chat_id из .env

TIMEZONE = 'Europe/Kiev'

MODE_24H = '24h'
MODE_DAYTIME = 'day'

DEFAULT_MODE = MODE_DAYTIME

if not API_TOKEN:
    print("❌ ОШИБКА: TELEGRAM_BOT_TOKEN не найден в .env файле")

if not CHAT_ID:
    print("❌ ОШИБКА: TELEGRAM_CHAT_ID не найден в .env файле")
else:
    print(f"✅ Chat_id загружен: {CHAT_ID}")