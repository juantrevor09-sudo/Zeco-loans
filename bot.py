# bot.py - For Render - in Zeco-loans repo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from flask import Flask, request, jsonify
import threading, os

BOT_TOKEN = "8868031652:AAF47ZGx7Qm3NcV9PcK81-J2yn1xHB7ywSM"
ADMIN_ID = 8510949694
store = {}
store_data = {}
app_flask = Flask(__name__)

@app_flask.route("/")
def home():
    return "ZECO Bot Running - Admin 8510949694 - OK"

@app_flask.route("/status")
def status():
    ref = request.args.get("ref")
    return jsonify({"ref": ref, "status": store.get(ref, "pending")})

@app_flask.route("/new-loan", methods=["POST"])
def new_loan():
    data = request.json
    ref = data.get("ref")
    store[ref] = "pending"
    store_data[ref] = data
    print(f"New loan {ref}: {data}")
    return jsonify({"ok": True})

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.from_user.id != ADMIN_ID:
        await q.answer("Only Admin can approve!", show_alert=True)
        return
    await q.answer()
    action, ref = q.data.split("_", 1)
    if action == "approve":
        store[ref] = "approved"
        await q.edit_message_text(f"✅ APPROVED {ref}\n\nClient was LOCKED, now UNLOCKED.\nClient will press CHECK IF ADMIN APPROVED and proceed.")
    else:
        store[ref] = "declined"
        await q.edit_message_text(f"❌ DECLINED {ref}\nClient stays locked as declined.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ZECO LOANS SA 🇿🇦\nBot Live on Render.\nApply on website. You will get APPROVE/DECLINE buttons.")

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id == ADMIN_ID:
        return
    user = update.message.from_user
    text = update.message.caption or update.message.text or ""
    ref = f"ZECO-{user.id}"
    store[ref] = "pending"
    kb = [[InlineKeyboardButton("✅ APPROVE", callback_data=f"approve_{ref}"), InlineKeyboardButton("❌ DECLINE", callback_data=f"decline_{ref}")]]
    if update.message.photo:
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"🔒 LOCKED {ref}\nFrom: {user.full_name}\n{text}", reply_markup=InlineKeyboardMarkup(kb))
    else:
        await context.bot.send_message(chat_id=ADMIN_ID, text=f"🔒 LOCKED {ref}\nFrom: {user.full_name}\n{text}", reply_markup=InlineKeyboardMarkup(kb))
    await update.message.reply_text(f"Ref {ref} - LOCKED until Admin approves.")

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_handler(MessageHandler(filters.PHOTO | (filters.TEXT & ~filters.COMMAND), handle_msg))
    print("ZECO Bot on Render - Admin 8510949694 only")
    app.run_polling()

if __name__ == "__main__":
    main()
