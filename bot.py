import os
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "PASTE_YOUR_TOKEN_HERE")
ADMIN_ID = 123456789  # change to your Telegram ID

app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return "ZECO Loans Bot is Live!"

# --- BOT HANDLERS ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("💰 Apply Loan", callback_data="apply")],
        [InlineKeyboardButton("📞 Support", callback_data="support")]
    ]
    await update.message.reply_text(
        "Welcome to ZECO Loans 🇰🇪\nFast, Easy Loans.\nChoose:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "apply":
        await query.edit_message_text("Send your Name + Amount + M-Pesa Number\nExample: John 5000 0712345678")
    elif query.data == "support":
        await query.edit_message_text("Contact support: @zeco_support")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    await update.message.reply_text(f"Received: {text}\nOur team will contact you soon. ZECO Loans.")
    # send to admin
    try:
        await context.bot.send_message(chat_id=ADMIN_ID, text=f"New Loan Request from {update.effective_user.first_name}:\n{text}")
    except:
        pass

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

def main():
    # Start Flask in background thread
    threading.Thread(target=run_flask, daemon=True).start()
    
    # Build bot - 20.7 correct way
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("ZECO Bot starting polling...")
    app.run_polling()

if __name__ == "__main__":
    main()
