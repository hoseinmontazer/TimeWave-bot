"""
Profile management handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from utils.middleware import auth_middleware, get_api_client
from utils.database import db


@auth_middleware
async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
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


@auth_middleware
async def notifications_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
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


def get_profile_conversation_handler():
    """Get profile conversation handler"""
    return [
        CommandHandler('profile', profile_command),
        CommandHandler('notifications', notifications_command)
    ]
