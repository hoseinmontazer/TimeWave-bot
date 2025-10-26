"""
Start and help command handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from utils.keyboards import get_main_menu_keyboard
from utils.database import db


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user = update.effective_user
    user_id = user.id
    
    welcome_text = f"""
👋 Welcome to TimeWave Bot, {user.first_name}!

I'm your personal assistant for attendance tracking and task management.

🔹 **Features:**
• ⏰ Clock in/out and track attendance
• ✅ Manage tasks with Google Tasks sync
• 👥 Collaborate with groups
• 📊 View reports and analytics
• 🔔 Get real-time notifications

"""
    
    if db.is_authenticated(user_id):
        session = db.get_session(user_id)
        welcome_text += f"✅ You're logged in as **{session['username']}**\n\n"
        welcome_text += "Use the menu below to get started! 👇"
        await update.message.reply_text(
            welcome_text,
            reply_markup=get_main_menu_keyboard(),
            parse_mode='Markdown'
        )
    else:
        welcome_text += "🔐 Please login to continue:\n"
        welcome_text += "Use /login to authenticate\n"
        welcome_text += "Or /register to create a new account"
        await update.message.reply_text(welcome_text, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command handler"""
    help_text = """
📚 **TimeWave Bot Commands**

**Authentication:**
/login - Login to your account
/register - Create a new account
/logout - Logout from your account

**Quick Access:**
/attendance - Attendance menu
/tasks - Task management menu
/reports - View reports and analytics

**Other:**
/profile - View your profile
/notifications - Check notifications
/help - Show this help message
/cancel - Cancel current operation

💡 **Tip:** Use the 2-column menu buttons for quick access!

**Main Menu Layout:**
📊 Dashboard    ⏰ Attendance
✅ Tasks        📈 Reports
🔔 Notifications ⚙️ Settings

**Settings Menu:**
👤 Profile      👥 Groups
❓ Help         🔙 Back
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel current operation"""
    await update.message.reply_text(
        "❌ Operation cancelled.",
        reply_markup=get_main_menu_keyboard()
    )
    return ConversationHandler.END
