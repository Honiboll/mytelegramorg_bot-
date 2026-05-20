import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler
)

TOKEN = "8643069102:AAG3TQUQ3AoladiKQTH4xVL8buYJ-Wt9ATE"
ADMIN_CHAT_ID = 7559039892  # آیدی عددی ادمین

PHOTO_SAVE_FOLDER = "received_photos"
if not os.path.exists(PHOTO_SAVE_FOLDER):
    os.makedirs(PHOTO_SAVE_FOLDER)

WAITING_FOR_REPLY = 1

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🛒 خرید", callback_data="buy")],
        [InlineKeyboardButton("@Honiboll 📞 ارتباط با ادمین", callback_data="contact")],
    ]
    await update.message.reply_text("لطفاً یک گزینه را انتخاب کنید:", reply_markup=InlineKeyboardMarkup(keyboard))

async def main_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "buy":
        await query.edit_message_text("💳 لیست قیمت‌ها:\nیک گیگ: 200 تومان\nپنج گیگ: 900 \nده گیگ: 1750\n5859831181667899\nامیر مهدی رحیمی \n6037998256624668\nپرهام نیکویی\nپس از واریز عکس رسید خود را ارسال کنید با تشکر از همراهی شما🙏❤️💞")
    elif query.data == "contact":
        await query.edit_message_text("👤 آیدی پشتیبان: @Honiboll")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]
    file = await photo.get_file()
    file_name = f"{user.id}_{update.message.date.timestamp()}.jpg"
    file_path = os.path.join(PHOTO_SAVE_FOLDER, file_name)
    await file.download_to_drive(file_path)
    print(f"عکس ذخیره شد: {file_path}")
    
    keyboard = [[InlineKeyboardButton("✍️ پاسخ به این کاربر", callback_data=f"reply_{user.id}")]]
    caption = f"📸 رسید از {user.first_name} (@{user.username})\nآیدی: {user.id}"
    await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=photo.file_id, caption=caption, reply_markup=InlineKeyboardMarkup(keyboard))
    await update.message.reply_text("✅ رسید دریافت شد. به زودی پاسخ می‌دهیم.")

async def reply_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = int(query.data.split("_")[1])
    context.user_data["reply_to_user_id"] = user_id
    await query.edit_message_text("پاسخ خود را بنویسید و ارسال کنید (یا /cancel برای لغو):")
    return WAITING_FOR_REPLY

async def send_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ADMIN_CHAT_ID:
        return ConversationHandler.END
    user_id = context.user_data.get("reply_to_user_id")
    if not user_id:
        await update.message.reply_text("خطا: کاربر نامشخص.")
        return ConversationHandler.END
    await context.bot.send_message(chat_id=user_id, text=f"📢 پاسخ ادمین:\n{update.message.text}")
    await update.message.reply_text("✅ پاسخ ارسال شد.")
    context.user_data.pop("reply_to_user_id", None)
    return ConversationHandler.END

async def cancel_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id == ADMIN_CHAT_ID:
        context.user_data.pop("reply_to_user_id", None)
        await update.message.reply_text("عملیات لغو شد.")
    return ConversationHandler.END

async def log_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.from_user:
        print(f"[لاگ] {update.message.from_user.first_name}: {update.message.text or 'عکس/فایل'}")

def main():
    app = Application.builder().token(TOKEN).connect_timeout(30).read_timeout(30).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(main_menu_callback, pattern="^(buy|contact)$"))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.ALL, log_all))
    
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(reply_callback, pattern="^reply_")],
        states={WAITING_FOR_REPLY: [MessageHandler(filters.TEXT & ~filters.COMMAND, send_reply)]},
        fallbacks=[CommandHandler("cancel", cancel_reply)],
    )
    app.add_handler(conv_handler)
    
    print("ربات روشن شد...")
    app.run_polling()

if __name__ == "__main__":
    main()