"""
Report and analytics handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from datetime import datetime
from utils.middleware import auth_middleware, get_api_client
from utils.keyboards import get_report_menu_keyboard
from utils.database import db


@auth_middleware
async def report_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show report menu"""
    await update.message.reply_text(
        "📊 **Reports & Analytics**\n\n"
        "View your attendance and task statistics!",
        reply_markup=get_report_menu_keyboard(),
        parse_mode='Markdown'
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle report button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    
    if not db.is_authenticated(user_id):
        await query.edit_message_text("🔒 Please login first with /login")
        return
    
    client = get_api_client(user_id)
    
    if query.data == "report_monthly":
        await monthly_report_handler(query, client)
    elif query.data == "report_trends":
        await trends_report_handler(query, client)
    elif query.data == "report_tasks":
        await task_report_handler(query, client)


async def monthly_report_handler(query, client):
    """Show monthly attendance report"""
    # Get user's groups first
    groups_result = client.get_groups()
    
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text(
            "❌ You need to be a member of a group to view reports.\n"
            "Join or create a group first!"
        )
        return
    
    group_id = groups_result['data'][0]['id']
    current_month = datetime.now().strftime("%Y-%m")
    
    result = client.get_monthly_report(group_id, current_month)
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    data = result['data']
    
    text = f"📊 **Monthly Report - {current_month}**\n\n"
    text += f"⏱️ Total Hours: {data.get('total_hours', 0)}\n"
    text += f"✅ Present Days: {data.get('present_days', 0)}\n"
    text += f"❌ Absent Days: {data.get('absent_days', 0)}\n"
    text += f"⚡ Overtime Hours: {data.get('overtime_hours', 0)}\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


async def trends_report_handler(query, client):
    """Show attendance trends"""
    result = client.get_attendance()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    records = result['data']
    
    if not records:
        await query.edit_message_text("📈 No data available for trends analysis")
        return
    
    # Calculate basic stats
    total_records = len(records)
    total_hours = sum(
        float(r.get('total_hours', '0').replace(':', '.')) 
        for r in records if r.get('total_hours')
    )
    avg_hours = total_hours / total_records if total_records > 0 else 0
    
    text = f"📈 **Attendance Trends**\n\n"
    text += f"📊 Total Records: {total_records}\n"
    text += f"⏱️ Average Hours/Day: {avg_hours:.2f}\n"
    text += f"📅 Period: Last {total_records} days\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


async def task_report_handler(query, client):
    """Show task summary"""
    result = client.get_tasks()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    
    if not tasks:
        await query.edit_message_text("✅ No tasks to analyze")
        return
    
    total = len(tasks)
    completed = sum(1 for t in tasks if t.get('is_complete'))
    pending = total - completed
    completion_rate = (completed / total * 100) if total > 0 else 0
    
    text = f"✅ **Task Summary**\n\n"
    text += f"📊 Total Tasks: {total}\n"
    text += f"✅ Completed: {completed}\n"
    text += f"⭕ Pending: {pending}\n"
    text += f"📈 Completion Rate: {completion_rate:.1f}%\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


def get_report_conversation_handler():
    """Get report conversation handler"""
    return CommandHandler('reports', report_menu)
