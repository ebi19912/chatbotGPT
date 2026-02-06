import requests
import speech_recognition as sr

# 🔑 جایگزین کن با توکن ربات تلگرام خودت
BOT_TOKEN = "BOT_TOKEN"
CHAT_ID = "222"  # آی‌دی چت یا کاربر
OPENAI_API_KEY = "OPENAI_API_KEY"

def recognize_speech():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 لطفاً صحبت کنید...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    
    try:
        text = recognizer.recognize_google(audio, language="fa-IR")  # تشخیص متن فارسی
        print("📝 متن تشخیص داده‌شده:", text)
        send_to_telegram(text)  # ارسال به تلگرام
    except sr.UnknownValueError:
        print("⛔ متوجه نشدم، لطفاً دوباره صحبت کنید!")
    except sr.RequestError:
        print("⚠️ مشکل در ارتباط با سرویس تشخیص گفتار!")

def send_to_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=payload)

if __name__ == "__main__":
    recognize_speech()


import nest_asyncio
nest_asyncio.apply()

import asyncio
import openai
from telegram import Update
from telegram.ext import Application, MessageHandler, filters

# جایگزین کن با توکن‌های خودت
#BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
#OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"

openai.api_key = OPENAI_API_KEY

async def chat_with_gpt(user_message):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": user_message}]
    )
    return response["choices"][0]["message"]["content"]

async def handle_message(update: Update, context):
    user_text = update.message.text
    print(f"📩 پیام دریافت شد: {user_text}")

    # ارسال پیام به GPT و دریافت پاسخ
    response = await chat_with_gpt(user_text)
    await update.message.reply_text(response)

async def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 ربات تلگرام فعال شد...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
