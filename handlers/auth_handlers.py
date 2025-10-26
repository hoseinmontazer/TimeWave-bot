"""
Authentication handlers for login and registration
"""

from telegram import Update
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters
)
from config import States
from utils.api_client import APIClient
from utils.database import db
from utils.keyboards import get_main_menu_keyboard, get_cancel_keyboard


# Login flow
async def login_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start login process"""
    await update.message.reply_text(
        "🔐 **Login to TimeWave**\n\n"
        "Please enter your email or username:",
        parse_mode='Markdown',
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_EMAIL


async def login_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive email"""
    context.user_data['login_email'] = update.message.text
    await update.message.reply_text(
        "🔑 Now enter your password:",
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_PASSWORD


async def login_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive password and authenticate"""
    email = context.user_data.get('login_email')
    password = update.message.text
    
    # Delete password message for security
    await update.message.delete()
    
    msg = await update.message.reply_text("🔄 Authenticating...")
    
    # Call API
    client = APIClient()
    result = client.login(email, password)
    
    if result['success']:
        data = result['data']
        user_id = update.effective_user.id
        
        # Save session
        db.save_session(
            user_id,
            data['access'],
            data['refresh'],
            email,
            email.split('@')[0]  # temporary username
        )
        
        # Delete the "Authenticating..." message
        await msg.delete()
        
        # Send new message with reply keyboard
        await update.message.reply_text(
            "✅ Login successful!\n\n"
            "Welcome back! Use the menu below to get started.",
            reply_markup=get_main_menu_keyboard()
        )
        
        # Clear user data
        context.user_data.clear()
        return ConversationHandler.END
    else:
        error_msg = result['error']
        status_code = result.get('status_code', 0)
        
        # Provide helpful error messages
        if status_code == 400:
            error_msg = "Invalid username/email or password."
        elif status_code == 401:
            error_msg = "Invalid credentials. Please check your username/email and password."
        elif 'Connection' in str(error_msg):
            error_msg = "Cannot connect to server. Please try again later."
        
        # Delete the "Authenticating..." message
        await msg.delete()
        
        # Send new message with error
        await update.message.reply_text(
            f"❌ Login failed\n\n"
            f"Error: {error_msg}\n\n"
            "💡 Tips:\n"
            "• You can use either email or username to login\n"
            "• Passwords are case-sensitive\n"
            "• Don't have an account? Use /register\n"
            "• Try again with /login"
        )
        context.user_data.clear()
        return ConversationHandler.END


# Registration flow
async def register_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start registration process"""
    await update.message.reply_text(
        "📝 **Register New Account**\n\n"
        "Let's create your TimeWave account!\n\n"
        "Please enter your email address:",
        parse_mode='Markdown',
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_EMAIL


async def register_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive email for registration"""
    context.user_data['reg_email'] = update.message.text
    await update.message.reply_text(
        "👤 Enter your username:",
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_REGISTER_USERNAME


async def register_username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive username"""
    context.user_data['reg_username'] = update.message.text
    await update.message.reply_text(
        "📛 Enter your first name:",
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_REGISTER_FIRSTNAME


async def register_firstname(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive first name"""
    context.user_data['reg_firstname'] = update.message.text
    await update.message.reply_text(
        "📛 Enter your last name:",
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_REGISTER_LASTNAME


async def register_lastname(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive last name"""
    context.user_data['reg_lastname'] = update.message.text
    await update.message.reply_text(
        "🔑 Create a password (min 8 characters):",
        reply_markup=get_cancel_keyboard()
    )
    return States.AUTH_REGISTER_PASSWORD


async def register_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Receive password and create account"""
    password = update.message.text
    
    # Delete password message
    await update.message.delete()
    
    if len(password) < 8:
        await update.message.reply_text(
            "❌ Password must be at least 8 characters long.\n"
            "Please try again:"
        )
        return States.AUTH_REGISTER_PASSWORD
    
    await update.message.reply_text("🔄 Creating your account...")
    
    # Call API
    client = APIClient()
    result = client.register(
        email=context.user_data['reg_email'],
        username=context.user_data['reg_username'],
        password=password,
        first_name=context.user_data['reg_firstname'],
        last_name=context.user_data['reg_lastname']
    )
    
    if result['success']:
        await update.message.reply_text(
            "✅ Account created successfully!\n\n"
            "Now please login with /login"
        )
        context.user_data.clear()
        return ConversationHandler.END
    else:
        await update.message.reply_text(
            f"❌ Registration failed: {result['error']}\n\n"
            "Please try again with /register"
        )
        return ConversationHandler.END


# Logout
async def logout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Logout user"""
    user_id = update.effective_user.id
    db.delete_session(user_id)
    await update.message.reply_text(
        "👋 You have been logged out successfully!\n\n"
        "Use /login to login again."
    )


def get_auth_conversation_handler():
    """Get authentication conversation handler"""
    login_handler = ConversationHandler(
        entry_points=[CommandHandler('login', login_start)],
        states={
            States.AUTH_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, login_email)],
            States.AUTH_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, login_password)],
        },
        fallbacks=[CommandHandler('cancel', lambda u, c: ConversationHandler.END)],
    )
    
    register_handler = ConversationHandler(
        entry_points=[CommandHandler('register', register_start)],
        states={
            States.AUTH_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_email)],
            States.AUTH_REGISTER_USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_username)],
            States.AUTH_REGISTER_FIRSTNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_firstname)],
            States.AUTH_REGISTER_LASTNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_lastname)],
            States.AUTH_REGISTER_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_password)],
        },
        fallbacks=[CommandHandler('cancel', lambda u, c: ConversationHandler.END)],
    )
    
    # Return a combined handler (we'll add both separately in main)
    return [login_handler, register_handler, CommandHandler('logout', logout)]


# Export as single handler for main.py
def get_auth_conversation_handler():
    """Return list of auth handlers"""
    return [
        ConversationHandler(
            entry_points=[CommandHandler('login', login_start)],
            states={
                States.AUTH_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, login_email)],
                States.AUTH_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, login_password)],
            },
            fallbacks=[CommandHandler('cancel', lambda u, c: ConversationHandler.END)],
        ),
        ConversationHandler(
            entry_points=[CommandHandler('register', register_start)],
            states={
                States.AUTH_EMAIL: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_email)],
                States.AUTH_REGISTER_USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_username)],
                States.AUTH_REGISTER_FIRSTNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_firstname)],
                States.AUTH_REGISTER_LASTNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_lastname)],
                States.AUTH_REGISTER_PASSWORD: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_password)],
            },
            fallbacks=[CommandHandler('cancel', lambda u, c: ConversationHandler.END)],
        ),
        CommandHandler('logout', logout)
    ]
