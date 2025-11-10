import telebot
from telebot import types
import sqlite3
import time
import os
import logging
from flask import Flask, request

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Получаем токен из переменных окружения (безопаснее)
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8273843209:AAGhlZI8WbEYsMGmulBnxxtH6qJ_eFyMKs8')

bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# Временное хранилище данных
user_data = {}
user_search_data = {}

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect('dating_bot.db', check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            gender TEXT,
            city TEXT,
            about TEXT,
            telegram TEXT,
            photo TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    logger.info("✅ База данных инициализирована")

# Вебхук маршрут для Render
@app.route('/')
def home():
    return "🤖 Бот знакомств работает! 🚀"

@app.route('/webhook', methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return ''
    else:
        return 'Invalid content type', 400

# Команда /start
@bot.message_handler(commands=['start'])
def main(message):
    try:
        conn = sqlite3.connect('dating_bot.db', check_same_thread=False)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM profiles WHERE user_id = ?', (message.from_user.id,))
        profile = cursor.fetchone()
        conn.close()
        
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        
        if profile:
            btn1 = types.KeyboardButton('📝 Моя анкета')
            btn2 = types.KeyboardButton('👀 Найти анкеты')
            btn3 = types.KeyboardButton('✏️ Изменить анкету')
            markup.add(btn1, btn2, btn3)
            welcome_text = 'С возвращением! Что хочешь сделать?'
        else:
            btn1 = types.KeyboardButton('📝 Создать анкету')
            markup.add(btn1)
            welcome_text = 'Привет! Я бот для знакомств 💕\nДля начала создай свою анкету!'
        
        bot.send_message(message.chat.id, welcome_text, reply_markup=markup)
        logger.info(f"👤 Пользователь {message.from_user.id} запустил бота")
    except Exception as e:
        logger.error(f"❌ Ошибка в /start: {e}")

# ... (ВСТАВЬ СЮДА ВЕСЬ ОСТАЛЬНОЙ КОД БОТА ИЗ ПРЕДЫДУЩЕГО СООБЩЕНИЯ)
# Тот самый код с созданием анкеты, поиском и т.д.
# Не меняй его, просто добавь в этот файл

# Запуск бота
if __name__ == '__main__':
    logger.info("🔄 Инициализация бота...")
    init_db()
    
    # Если на Render - используем вебхуки, иначе поллинг
    if os.environ.get('RENDER'):
        # На Render используем вебхуки
        bot.remove_webhook()
        time.sleep(1)
        
        # Получаем URL нашего приложения на Render
        render_url = os.environ.get('RENDER_EXTERNAL_URL')
        if render_url:
            webhook_url = f"{render_url}/webhook"
            bot.set_webhook(url=webhook_url)
            logger.info(f"🌐 Вебхук установлен: {webhook_url}")
        
        # Запускаем Flask сервер
        port = int(os.environ.get('PORT', 5000))
        app.run(host='0.0.0.0', port=port)
    else:
        # Локально используем поллинг
        logger.info("🖥️ Локальный запуск (поллинг)...")
        while True:
            try:
                bot.polling(none_stop=True, timeout=30)
            except Exception as e:
                logger.error(f"❌ Ошибка подключения: {e}")
                time.sleep(10)