import os
import telebot
from flask import Flask, request, abort

# ⚠️ Токен читается из переменных окружения, не вписывайте его в код
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
if not TOKEN:
    raise ValueError("Не настроена переменная окружения TELEGRAM_BOT_TOKEN")

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Получаем публичный домен, автоматически назначаемый Render
WEBHOOK_PATH = '/webhook'
WEBHOOK_URL = f"{os.getenv('RENDER_EXTERNAL_URL')}{WEBHOOK_PATH}"

@app.route(WEBHOOK_PATH, methods=['POST'])
def webhook():
    if request.headers.get('content-type') == 'application/json':
        json_string = request.get_data().decode('utf-8')
        update = telebot.types.Update.de_json(json_string)
        bot.process_new_updates([update])
        return ''
    else:
        abort(403)

@app.route('/')
def index():
    return "Bot is running."

# Ваша логика бота (пример: ответ на /start и повтор текста)
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Бот развернут на Render.")

@bot.message_handler(content_types=['text'])
def echo_text(message):
    if message.text == '/start':
        return
    bot.reply_to(message, f"Ты написал: {message.text}")

# При запуске устанавливаем Webhook (сначала удаляем старый, чтобы избежать остаточных конфликтов)
if __name__ == '__main__':
    bot.remove_webhook()
    bot.set_webhook(url=WEBHOOK_URL)
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
