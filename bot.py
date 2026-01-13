import telebot
import schedule
import threading
import time
import logging
from datetime import datetime
import pytz

from config import *

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(API_TOKEN)

ukraine_tz = pytz.timezone(TIMEZONE)

current_mode = DEFAULT_MODE

def get_current_time_ukraine():
    """Получить текущее время в украинской тайм-зоне"""
    return datetime.now(ukraine_tz)

def should_send_message():
    """
    Определить, нужно ли отправлять сообщение в текущее время
    в зависимости от выбранного режима
    """
    now = get_current_time_ukraine()
    current_hour = now.hour

    if current_mode == MODE_24H:
        return True

    elif current_mode == MODE_DAYTIME:
        return 7 <= current_hour < 23

    return False

def send_reminder():
    """Отправить напоминание"""
    if not should_send_message():
        return

    try:
        message = "РАБОТАЙ!"

        bot.send_message(CHAT_ID, message)
        logger.info(f"Напоминание отправлено")

    except Exception as e:
        logger.error(f"Ошибка при отправке: {e}")

def setup_schedule():
    """Настроить расписание отправки сообщений"""
    schedule.clear()

    for hour in range(0, 24, 2):  # Шаг 2 часа
        schedule.every().day.at(f"{hour:02d}:00").do(send_reminder)

    logger.info("Расписание настроено (каждые 2 часа)")

def run_scheduler():
    """Запустить планировщик в отдельном потоке"""
    setup_schedule()

    while True:
        try:
            schedule.run_pending()
            time.sleep(1)  # Проверяем каждую секунду
        except Exception as e:
            logger.error(f"Ошибка в планировщике: {e}")
            time.sleep(60)  # Ждем минуту при ошибке


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    """Приветственное сообщение"""
    welcome_text = """
👋 Привет! Я бот-напоминалка.

Я буду отправлять вам напоминания каждые 2 часа.

📋 **Доступные команды:**
/status - Показать текущий статус
/mode_24h - Режим: круглосуточно (24/7)
/mode_day - Режим: только днем (7:00-23:00)
/test - Отправить тестовое напоминание
/next - Когда следующее напоминание
    """
    bot.reply_to(message, welcome_text.strip())

@bot.message_handler(commands=['status'])
def show_status(message):
    """Показать статус бота"""
    now = get_current_time_ukraine()
    time_str = now.strftime("%H:%M:%S")
    date_str = now.strftime("%d.%m.%Y")

    if current_mode == MODE_24H:
        mode_status = "🔄 Круглосуточно (24/7)"
        schedule_info = "Напоминания каждые 2 часа"
    else:
        mode_status = "☀️ Только днем (7:00-23:00)"
        schedule_info = "Напоминания каждые 2 часа с 7:00 до 23:00"

    status_text = f"""
📊 **Статус бота:**

{mode_status}
⏰ Текущее время: {time_str}
📅 Дата: {date_str}
📍 Часовой пояс: Украина (Киев)
📨 {schedule_info}
✅ Бот активен
    """
    bot.reply_to(message, status_text.strip())

@bot.message_handler(commands=['mode_24h'])
def set_mode_24h(message):
    """Включить круглосуточный режим"""
    global current_mode
    current_mode = MODE_24H
    setup_schedule()

    bot.reply_to(message, "✅ Режим изменен на: КРУГЛОСУТОЧНО (24/7)\n\nТеперь напоминания будут приходить каждые 2 часа, даже ночью.")

@bot.message_handler(commands=['mode_day'])
def set_mode_day(message):
    """Включить дневной режим"""
    global current_mode
    current_mode = MODE_DAYTIME
    setup_schedule()

    bot.reply_to(message, "✅ Режим изменен на: ТОЛЬКО ДНЕМ (7:00-23:00)\n\nНапоминания будут приходить каждые 2 часа только с 7:00 до 23:00.")

@bot.message_handler(commands=['test'])
def send_test(message):
    """Отправить тестовое напоминание"""
    test_message = "🧪 Это тестовое напоминание!"
    bot.reply_to(message, test_message)
    logger.info("Отправлено тестовое напоминание")

@bot.message_handler(commands=['next'])
def next_reminder(message):
    """Показать, когда следующее напоминание"""
    now = get_current_time_ukraine()
    current_hour = now.hour

    if current_mode == MODE_DAYTIME and (current_hour < 7 or current_hour >= 23):
        next_time = "07:00 (после ночного перерыва)"
    else:
        next_hour = current_hour + (2 - current_hour % 2)
        if next_hour >= 24:
            next_hour = 0 if current_mode == MODE_24H else 7

        next_time = f"{next_hour:02d}:00"

    response = f"⏰ Следующее напоминание в {next_time}"
    bot.reply_to(message, response)

def main():
    """Основная функция запуска бота"""
    logger.info("Запуск Telegram бота...")

    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()

    try:
        start_msg = f"""
🤖 **Бот запущен!**
📡 Режим: {'Круглосуточно' if current_mode == MODE_24H else 'Только днем'}
⏰ Напоминания каждые 2 часа
✅ Готов к работе!
        """
        bot.send_message(CHAT_ID, start_msg.strip())
    except Exception as e:
        logger.error(f"Не удалось отправить стартовое сообщение: {e}")

    logger.info("Бот запущен и ожидает команд...")
    bot.polling(none_stop=True)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")