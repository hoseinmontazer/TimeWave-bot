"""
Menu button handlers for reply keyboard
"""

from telegram import Update
from telegram.ext import ContextTypes
from utils.database import db
from utils.middleware import get_api_client
from utils.keyboards import (
    get_attendance_menu_keyboard,
    get_task_menu_keyboard,
    get_group_menu_keyboard,
    get_report_menu_keyboard
)


async def handle_menu_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle menu button presses from reply keyboard"""
    text = update.message.text
    user_id = update.effective_user.id
    
    # Check if user is authenticated for protected actions
    if not db.is_authenticated(user_id) and text not in ['❓ Help']:
        await update.message.reply_text(
            "🔒 Please login first!\n"
            "Use /login to authenticate."
        )
        return
    
    # Handle different menu buttons
    if text == '📊 Dashboard':
        await show_dashboard(update, context)
    
    elif text == '⏰ Attendance':
        await update.message.reply_text(
            "⏰ **Attendance Management**\n\n"
            "What would you like to do?",
            reply_markup=get_attendance_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif text == '✅ Tasks':
        await update.message.reply_text(
            "✅ **Task Management**\n\n"
            "Manage your tasks and stay organized!",
            reply_markup=get_task_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif text == '📈 Reports':
        await update.message.reply_text(
            "📊 **Reports & Analytics**\n\n"
            "View your attendance and task statistics!",
            reply_markup=get_report_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif text == '🔔 Notifications':
        await show_notifications(update, context)
    
    elif text == '⚙️ Settings':
        from utils.keyboards import get_settings_menu_keyboard
        await update.message.reply_text(
            "⚙️ **Settings**\n\n"
            "Manage your profile, groups, and preferences.",
            reply_markup=get_settings_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif text == '👤 Profile':
        await show_profile(update, context)
    
    elif text == '👥 Groups':
        await update.message.reply_text(
            "👥 **Group Management**\n\n"
            "Manage your groups and collaborate with team members!",
            reply_markup=get_group_menu_keyboard(),
            parse_mode='Markdown'
        )
    
    elif text == '❓ Help':
        await show_help(update, context)
    
    elif text == '🔙 Back to Menu':
        await update.message.reply_text(
            "📱 **Main Menu**\n\n"
            "Welcome back! Choose an option below:",
            reply_markup=get_main_menu_keyboard(),
            parse_mode='Markdown'
        )


async def show_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show dashboard overview"""
    from datetime import datetime
    user_id = update.effective_user.id
    client = get_api_client(user_id)
    
    msg = await update.message.reply_text("🔄 Loading dashboard...")
    
    # Get current month attendance
    current_month = datetime.now().strftime("%Y-%m")
    groups_result = client.get_groups()
    
    text = "📊 **Dashboard Overview**\n\n"
    
    # Today's date
    today = datetime.now().strftime("%Y-%m-%d")
    text += f"📅 Today: {today}\n\n"
    
    # Get attendance for current month
    if groups_result['success'] and groups_result['data']:
        group_id = groups_result['data'][0]['id']
        att_result = client.get_attendance(group_id=group_id, month=current_month)
        
        if att_result['success']:
            records = att_result['data']
            
            # Find today's record
            today_record = next((r for r in records if r.get('date') == today), None)
            
            if today_record:
                text += "**Today's Attendance:**\n"
                text += f"⏱️ Total Hours: {today_record.get('total_hours', 'N/A')}\n"
                text += f"📊 Records: {today_record.get('total_records', 0)}\n\n"
            else:
                text += "**Today's Attendance:**\n"
                text += "❌ Not clocked in yet\n\n"
            
            # Month summary
            if records:
                total_days = len(records)
                total_hours = sum(
                    float(r.get('total_hours', '0:0').replace(':', '.').split('.')[0]) +
                    float(r.get('total_hours', '0:0').replace(':', '.').split('.')[1]) / 60
                    for r in records if r.get('total_hours')
                )
                
                text += f"**This Month ({current_month}):**\n"
                text += f"📅 Days Worked: {total_days}\n"
                text += f"⏱️ Total Hours: {total_hours:.1f}h\n"
                text += f"📊 Avg Hours/Day: {(total_hours/total_days):.1f}h\n\n"
    
    # Get tasks
    task_result = client.get_tasks()
    if task_result['success']:
        tasks = task_result['data'].get('tasks', [])
        pending = [t for t in tasks if not t.get('is_complete')]
        completed = [t for t in tasks if t.get('is_complete')]
        
        text += "**Tasks:**\n"
        text += f"⭕ Pending: {len(pending)}\n"
        text += f"✅ Completed: {len(completed)}\n"
        if tasks:
            completion_rate = (len(completed) / len(tasks)) * 100
            text += f"📈 Completion: {completion_rate:.1f}%\n"
    
    await msg.edit_text(text, parse_mode='Markdown')


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user profile"""
    user_id = update.effective_user.id
    client = get_api_client(user_id)
    
    result = client.get_profile()
    
    if not result['success']:
        await update.message.reply_text(f"❌ Error: {result['error']}")
        return
    
    profile = result['data']
    user_data = profile.get('user', {})
    
    text = f"👤 **Your Profile**\n\n"
    text += f"**Name:** {user_data.get('first_name', '')} {user_data.get('last_name', '')}\n"
    text += f"**Username:** {user_data.get('username', 'N/A')}\n"
    text += f"**Email:** {user_data.get('email', 'N/A')}\n"
    
    if profile.get('phone'):
        text += f"**Phone:** {profile['phone']}\n"
    
    if profile.get('bio'):
        text += f"\n**Bio:** {profile['bio']}\n"
    
    await update.message.reply_text(text, parse_mode='Markdown')


async def show_notifications(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show notifications"""
    user_id = update.effective_user.id
    client = get_api_client(user_id)
    
    result = client.get_notifications()
    
    if not result['success']:
        await update.message.reply_text(f"❌ Error: {result['error']}")
        return
    
    notifications = result['data']
    
    if not notifications:
        await update.message.reply_text(
            "🔔 No new notifications!\n\n"
            "You're all caught up! ✅"
        )
        return
    
    text = f"🔔 **Notifications** ({len(notifications)})\n\n"
    
    for notif in notifications[:10]:  # Show last 10
        emoji = "📬"
        if notif.get('notification_type') == 'task_assignment':
            emoji = "✅"
        elif notif.get('notification_type') == 'att_req_approved':
            emoji = "✅"
        elif notif.get('notification_type') == 'att_req_rejected':
            emoji = "❌"
        
        text += f"{emoji} {notif.get('message', 'No message')}\n"
        text += f"   📅 {notif.get('created_at', 'N/A')[:10]}\n\n"
    
    await update.message.reply_text(text, parse_mode='Markdown')


async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    help_text = """
📚 **TimeWave Bot Help**

**Main Menu:**
• 📊 Dashboard - View overview & stats
• ⏰ Attendance - Clock in/out & records
• ✅ Tasks - Manage your tasks
• 📈 Reports - View analytics
• 🔔 Notifications - Check alerts
• ⚙️ Settings - Profile, groups & help

**Attendance:**
• 🟢 Clock In - Record arrival
• 🔴 Clock Out - Record exit
• 📋 View Records - See history
• 📝 Modify - Request changes
• ⏳ Pending - Check requests

**Quick Commands:**
/login - Login to account
/register - Create account
/logout - Logout
/help - Show this help

**Tips:**
• Use 2-column menus for quick access
• Navigate with « Back buttons
• Check dashboard for daily summary
• Review attendance monthly

Need more help? Use /start to restart.
"""
    await update.message.reply_text(help_text, parse_mode='Markdown')
