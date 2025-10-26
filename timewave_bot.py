"""
TimeWave Telegram Bot - Main Entry Point
A comprehensive bot for attendance and task management
"""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    ContextTypes
)

from config import BOT_TOKEN
from handlers import (
    auth_handlers,
    attendance_handlers,
    task_handlers,
    group_handlers,
    report_handlers,
    profile_handlers,
    menu_handlers
)
from handlers.start_handler import start, help_command, cancel
from utils.middleware import auth_middleware

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")
    
    # Try to notify user
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "❌ An error occurred. Please try again.\n"
                "If the problem persists, use /start to restart."
            )
    except:
        pass


async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle data from Web App"""
    import json
    from utils.middleware import get_api_client
    from utils.keyboards import get_main_menu_keyboard
    from utils.database import db
    
    logger.info("=" * 50)
    logger.info("WEB APP DATA HANDLER CALLED!")
    logger.info(f"Update type: {type(update)}")
    
    user_id = update.effective_user.id
    logger.info(f"User ID: {user_id}")
    
    # Send immediate acknowledgment to user
    try:
        await update.message.reply_text("🔄 Received data from web app, processing...")
    except Exception as e:
        logger.error(f"Failed to send acknowledgment: {e}")
    
    # Check if web_app_data exists
    if not update.effective_message:
        logger.error("No effective_message in update")
        await update.message.reply_text("❌ Error: No message data received")
        return
        
    if not update.effective_message.web_app_data:
        logger.error("No web_app_data in effective_message")
        await update.message.reply_text("❌ Error: No web app data received")
        return
    
    raw_data = update.effective_message.web_app_data.data
    logger.info(f"Raw Web App Data: {raw_data}")
    logger.info(f"Data type: {type(raw_data)}")
    logger.info("=" * 50)
    
    # Check authentication first
    if not db.is_authenticated(user_id):
        await update.message.reply_text(
            "🔒 Please login first with /login",
            reply_markup=get_main_menu_keyboard()
        )
        return
    
    try:
        # Get data from web app
        data = json.loads(raw_data)
        
        # LOG ALL DATA RECEIVED
        logger.info("=" * 60)
        logger.info("📥 DATA RECEIVED FROM WEB APP:")
        logger.info("=" * 60)
        logger.info(f"📅 Date: {data.get('date', 'N/A')}")
        logger.info(f"🟢 Arrival Time: {data.get('arrival', 'N/A')}")
        logger.info(f"🔴 Exit Time: {data.get('exit', 'N/A')}")
        logger.info(f"📝 Reason: {data.get('reason', 'N/A')}")
        logger.info(f"📦 Full JSON: {json.dumps(data, indent=2)}")
        logger.info("=" * 60)
        
        # Get user's group
        client = get_api_client(user_id)
        groups_result = client.get_groups()
        logger.info(f"Groups result: {groups_result}")
        
        if not groups_result['success'] or not groups_result['data']:
            await update.message.reply_text(
                "❌ Error: You need to be a member of a group.",
                reply_markup=get_main_menu_keyboard()
            )
            return
        
        group_id = groups_result['data'][0]['id']
        logger.info(f"Using group ID: {group_id}")
        
        # Validate that at least one time is provided
        arrival_time = data.get('arrival')
        exit_time = data.get('exit')
        
        logger.info(f"Arrival time value: '{arrival_time}' (type: {type(arrival_time)})")
        logger.info(f"Exit time value: '{exit_time}' (type: {type(exit_time)})")
        
        if not arrival_time and not exit_time:
            logger.error("Both arrival and exit times are empty!")
            await update.message.reply_text(
                "❌ **Invalid Request**\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                "Please provide at least arrival or exit time.\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=get_main_menu_keyboard(),
                parse_mode='Markdown'
            )
            return
        
        # Show processing message with animation
        processing_msg = await update.message.reply_text(
            "⏳ Processing your request...\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▓▓▓▓▓▓▓░░░░░░░░░░░░░ 35%"
        )
        
        # Prepare request data
        request_data = {
            'group_id': group_id,
            'attendance_id': None,
            'arrival_time': arrival_time,
            'exit_time': exit_time,
            'reason': data['reason'],
            'date': data['date']
        }
        
        logger.info("=" * 60)
        logger.info("📤 SENDING TO API:")
        logger.info("=" * 60)
        logger.info(f"Request data: {json.dumps(request_data, indent=2)}")
        logger.info("=" * 60)
        
        # Submit the request
        result = client.create_attendance_request(**request_data)
        
        logger.info("=" * 60)
        logger.info("📨 API RESPONSE:")
        logger.info("=" * 60)
        logger.info(f"Success: {result.get('success', False)}")
        logger.info(f"Response: {json.dumps(result, indent=2)}")
        logger.info("=" * 60)
        
        # Delete processing message
        await processing_msg.delete()
        
        if result['success']:
            logger.info("✅ Request submitted successfully!")
            
            # Build success message
            success_text = "✅ **Request Submitted Successfully!**\n\n"
            success_text += "━━━━━━━━━━━━━━━━━━━━\n"
            success_text += f"📅 **Date:** {data['date']}\n"
            
            if data.get('arrival'):
                success_text += f"🟢 **Arrival:** {data['arrival']}\n"
            if data.get('exit'):
                success_text += f"🔴 **Exit:** {data['exit']}\n"
            
            success_text += f"📝 **Reason:** {data['reason']}\n"
            success_text += "━━━━━━━━━━━━━━━━━━━━\n\n"
            success_text += "⏳ Your request has been sent for approval.\n"
            success_text += "📬 You'll be notified once it's reviewed.\n\n"
            success_text += "💡 Track status: ⏰ Attendance → 📋 Pending Requests"
            
            await update.message.reply_text(
                success_text,
                reply_markup=get_main_menu_keyboard(),
                parse_mode='Markdown'
            )
            logger.info("Confirmation message sent to user")
        else:
            error_msg = result.get('error', 'Unknown error')
            status_code = result.get('status_code', 'N/A')
            logger.error(f"❌ Request failed: {error_msg} (Status: {status_code})")
            
            # Build detailed error message
            error_text = f"❌ **Request Failed**\n\n"
            error_text += f"━━━━━━━━━━━━━━━━━━━━\n"
            error_text += f"⚠️ Error: {error_msg}\n"
            if status_code != 'N/A':
                error_text += f"📊 Status Code: {status_code}\n"
            error_text += f"━━━━━━━━━━━━━━━━━━━━\n\n"
            error_text += "Please try again or contact support."
            
            await update.message.reply_text(
                error_text,
                reply_markup=get_main_menu_keyboard(),
                parse_mode='Markdown'
            )
    except Exception as e:
        logger.error("=" * 60)
        logger.error("❌ EXCEPTION OCCURRED:")
        logger.error("=" * 60)
        logger.error(f"Exception type: {type(e).__name__}")
        logger.error(f"Exception message: {str(e)}")
        logger.error(f"Full traceback:", exc_info=True)
        logger.error("=" * 60)
        
        await update.message.reply_text(
            "❌ **Error Processing Request**\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "Something went wrong while processing your request.\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "Please try again or contact support.",
            reply_markup=get_main_menu_keyboard(),
            parse_mode='Markdown'
        )


def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add error handler
    application.add_error_handler(error_handler)

    # IMPORTANT: Add web app data handler FIRST before anything else
    logger.info("Registering Web App Data Handler (PRIORITY)...")
    application.add_handler(MessageHandler(
        filters.StatusUpdate.WEB_APP_DATA,
        handle_web_app_data
    ), group=0)  # Group 0 = highest priority

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("cancel", cancel))

    # Add authentication handlers (returns list)
    auth_handler_list = auth_handlers.get_auth_conversation_handler()
    for handler in auth_handler_list:
        application.add_handler(handler)

    # Add other conversation handlers
    application.add_handler(attendance_handlers.get_attendance_conversation_handler())
    # Note: Request creation uses Web App instead of conversation
    application.add_handler(task_handlers.get_task_conversation_handler())
    application.add_handler(group_handlers.get_group_conversation_handler())
    application.add_handler(report_handlers.get_report_conversation_handler())
    
    # Add profile handlers (returns list)
    profile_handler_list = profile_handlers.get_profile_conversation_handler()
    for handler in profile_handler_list:
        application.add_handler(handler)

    # Add text message handlers for menu buttons (lower priority)
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        menu_handlers.handle_menu_button
    ), group=1)  # Group 1 = lower priority

    # Add callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(attendance_handlers.button_callback, pattern="^att_"))
    application.add_handler(CallbackQueryHandler(task_handlers.button_callback, pattern="^task_"))
    application.add_handler(CallbackQueryHandler(group_handlers.button_callback, pattern="^group_"))
    application.add_handler(CallbackQueryHandler(report_handlers.button_callback, pattern="^report_"))

    # Start the bot
    logger.info("Starting TimeWave Bot...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
