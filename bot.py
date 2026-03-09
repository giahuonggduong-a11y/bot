Python 3.14.3 (tags/v3.14.3:323c59a, Feb  3 2026, 16:04:56) [MSC v.1944 64 bit (AMD64)] on win32
Enter "help" below or click "Help" above for more information.
>>> import random
... import asyncio
... import os
... import subprocess
... import sys
... 
... # auto-install dependencies
... try:
...     from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
...     from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
...     from aiohttp import web
... except:
...     subprocess.check_call([sys.executable, "-m", "pip", "install", "python-telegram-bot==20.7", "aiohttp"])
...     from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
...     from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
...     from aiohttp import web
... 
... TOKEN = os.getenv("TOKEN")
... CUSTOM_MESSAGE = "✅ You passed the captcha, join the channel http://t.me/+_-kLSN2ul783Yjg0"
... answers = {}
... 
... # ------ Captcha functions ------
... def captcha():
...     a = random.randint(1, 10)
...     b = random.randint(1, 10)
...     correct = a + b
...     options = [correct]
...     while len(options) < 4:
...         x = correct + random.randint(-5, 5)
...         if x > 0 and x not in options:
...             options.append(x)
...     random.shuffle(options)
...     return f"{a} + {b}", correct, options
... 
... async def send_captcha(chat_id, context):
...     q, correct, options = captcha()
...     answers[chat_id] = correct
...     keyboard = [[InlineKeyboardButton(str(o), callback_data=str(o))] for o in options]
...     await context.bot.send_message(
...         chat_id,
...         f"Solve captcha:\n\n{q} = ?",
...         reply_markup=InlineKeyboardMarkup(keyboard)
...     )
... 
... # ------ Bot handlers ------
... async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_captcha(update.effective_chat.id, context)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat = query.message.chat.id
    selected = int(query.data)
    correct = answers.get(chat)

    if selected != correct:
        await query.edit_message_text("❌ Wrong answer. Try again.")
        await send_captcha(chat, context)
        return

    msg = await context.bot.send_message(chat, CUSTOM_MESSAGE)
    await asyncio.sleep(5)
    try:
        await msg.delete()
    except:
        pass
    await context.bot.send_message(chat, "⏰ Time ran out. Retry captcha.")
    await send_captcha(chat, context)

# ------ Keep-Alive Webserver ------
async def handle(request):
    return web.Response(text="Bot is alive!")

async def keep_alive():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', int(os.environ.get("PORT", 8000)))
    await site.start()
    print("Keep-alive server started")

    # Ping yourself every 5 minutes to prevent sleeping
    while True:
        await asyncio.sleep(300)
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                url = f"http://127.0.0.1:{os.environ.get('PORT',8000)}"
                await session.get(url)
        except:
            pass

# ------ Main ------
async def main():
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button))

    # start keep-alive server in background
    asyncio.create_task(keep_alive())

    print("Bot running 24/7...")
    await application.run_polling()

if __name__ == "__main__":
