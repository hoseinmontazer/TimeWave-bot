"""
Group management handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from utils.middleware import auth_middleware, get_api_client
from utils.keyboards import get_group_menu_keyboard
from utils.database import db


@auth_middleware
async def group_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show group menu"""
    await update.message.reply_text(
        "👥 **Group Management**\n\n"
        "Manage your groups and collaborate with team members!",
        reply_markup=get_group_menu_keyboard(),
        parse_mode='Markdown'
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle group button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    
    if not db.is_authenticated(user_id):
        await query.edit_message_text("🔒 Please login first with /login")
        return
    
    client = get_api_client(user_id)
    
    if query.data == "group_list":
        await list_groups_handler(query, client)
    elif query.data == "group_members":
        await group_members_handler(query, client)


async def list_groups_handler(query, client):
    """List user's groups"""
    result = client.get_groups()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    groups = result['data']
    
    if not groups:
        await query.edit_message_text(
            "👥 You're not a member of any group yet.\n\n"
            "Create your first group or ask an admin to add you!"
        )
        return
    
    text = f"👥 **Your Groups** ({len(groups)})\n\n"
    for group in groups:
        text += f"• **{group['name']}**\n"
        text += f"  {group.get('description', 'No description')}\n\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


async def group_members_handler(query, client):
    """Show group members"""
    result = client.get_groups()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    groups = result['data']
    
    if not groups:
        await query.edit_message_text("❌ No groups found")
        return
    
    # Show first group's details
    group_id = groups[0]['id']
    details_result = client.get_group_details(group_id)
    
    if not details_result['success']:
        await query.edit_message_text(f"❌ Error: {details_result['error']}")
        return
    
    group_data = details_result['data'].get('data', {}).get('group', {})
    members = group_data.get('members', [])
    
    text = f"👥 **{group_data.get('name')} Members**\n\n"
    for member in members:
        role_emoji = "👑" if member.get('role') == 'admin' else "👤"
        text += f"{role_emoji} {member.get('name', 'Unknown')}\n"
        text += f"   📧 {member.get('email', 'N/A')}\n\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


def get_group_conversation_handler():
    """Get group conversation handler"""
    return CommandHandler('groups', group_menu)
