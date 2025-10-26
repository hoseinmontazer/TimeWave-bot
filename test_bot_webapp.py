#!/usr/bin/env python3
"""
Simple test to check if bot can receive web app data
Run this and then try the web app
"""

import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv

load_dotenv()

# Enable detailed logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Test handler for web app data"""
    logger.info("=" * 60)
    logger.info("🎉 WEB APP DATA RECEIVED!")
    logger.info("=" * 60)
    
    if update.effective_message and update.effective_message.web_app_data:
        data = update.effective_message.web_app_data.data
        logger.info(f"Data: {data}")
        
        await update.message.reply_text(
            f"✅ Bot received data from web app!\n\n"
            f"Data: {data[:100]}...\n\n"
            f"Length: {len(data)} characters"
        )
    else:
        logger.error("No web app data in update")
        await update.message.reply_text("❌ No web app data received")
    
    logger.info("=" * 60)

async def handle_any_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle any other message"""
    logger.info(f"Regular message: {update.message.text if update.message else 'No text'}")
    await update.message.reply_text(
        "👋 Bot is running!\n\n"
        "Try opening the web app and submitting the form."
    )

def main():
    """Run the test bot"""
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN not found in .env file!")
        return
    
    print("=" * 60)
    print("🤖 Starting Test Bot")
    print("=" * 60)
    print("This bot will:")
    print("1. Listen for web app data")
    print("2. Log when data is received")
    print("3. Reply to confirm receipt")
    print("=" * 60)
    print("\nNow try using the web app in Telegram...")
    print("Press Ctrl+C to stop\n")
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add web app data handler
    application.add_handler(MessageHandler(
        filters.StatusUpdate.WEB_APP_DATA,
        handle_web_app_data
    ))
    
    # Add handler for any other message
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        handle_any_message
    ))
    
    # Start polling with ALL update types
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Test bot stopped")
