#!/usr/bin/env python3
"""
Check if bot is receiving ANY updates at all
"""

import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

async def handle_any_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Log ANY update received"""
    logger.info("=" * 60)
    logger.info("UPDATE RECEIVED!")
    logger.info("=" * 60)
    logger.info(f"Update ID: {update.update_id}")
    logger.info(f"Update type: {type(update)}")
    
    if update.message:
        logger.info(f"Message: {update.message}")
        logger.info(f"Message text: {update.message.text if update.message.text else 'No text'}")
        logger.info(f"Has web_app_data: {hasattr(update.message, 'web_app_data') and update.message.web_app_data is not None}")
        
        if hasattr(update.message, 'web_app_data') and update.message.web_app_data:
            logger.info("🎉 WEB APP DATA FOUND!")
            logger.info(f"Data: {update.message.web_app_data.data}")
            
            await update.message.reply_text(
                f"✅ Received web app data!\n\n"
                f"Data: {update.message.web_app_data.data[:100]}..."
            )
        else:
            await update.message.reply_text(
                f"Received message: {update.message.text if update.message.text else 'No text'}"
            )
    
    logger.info("=" * 60)

def main():
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN not found!")
        return
    
    print("=" * 60)
    print("🔍 Bot Update Checker")
    print("=" * 60)
    print("This will log EVERY update the bot receives")
    print("Send any message to the bot to test")
    print("Try the web app to see if data is received")
    print("=" * 60)
    print("\nPress Ctrl+C to stop\n")
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Catch ALL messages
    application.add_handler(MessageHandler(
        filters.ALL,
        handle_any_update
    ))
    
    # Run with ALL update types
    logger.info("Starting bot with ALL update types...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Stopped")
