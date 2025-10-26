"""
Task management handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters
from datetime import datetime, timedelta
from config import States
from utils.middleware import auth_middleware, get_api_client
from utils.keyboards import (
    get_task_menu_keyboard, get_tasks_keyboard, 
    get_task_actions_keyboard, get_groups_keyboard
)
from utils.database import db


@auth_middleware
async def task_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show task menu"""
    await update.message.reply_text(
        "✅ **Task Management**\n\n"
        "Manage your tasks and stay organized!",
        reply_markup=get_task_menu_keyboard(),
        parse_mode='Markdown'
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle task button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    
    if not db.is_authenticated(user_id):
        await query.edit_message_text("🔒 Please login first with /login")
        return
    
    client = get_api_client(user_id)
    
    if query.data == "task_list":
        await list_tasks_handler(query, client)
    elif query.data == "task_today":
        await today_tasks_handler(query, client)
    elif query.data == "task_overdue":
        await overdue_tasks_handler(query, client)
    elif query.data.startswith("task_view_"):
        task_id = int(query.data.split("_")[2])
        await view_task_handler(query, client, task_id)
    elif query.data.startswith("task_toggle_"):
        task_id = int(query.data.split("_")[2])
        await toggle_task_handler(query, client, task_id)
    elif query.data.startswith("task_delete_"):
        task_id = int(query.data.split("_")[2])
        await delete_task_handler(query, client, task_id)


async def list_tasks_handler(query, client):
    """List all tasks"""
    result = client.get_tasks()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    
    if not tasks:
        await query.edit_message_text(
            "📋 No tasks found.\n\n"
            "Create your first task with /newtask"
        )
        return
    
    await query.edit_message_text(
        f"✅ **Your Tasks** ({len(tasks)} total)\n\n"
        "Select a task to view details:",
        reply_markup=get_tasks_keyboard(tasks),
        parse_mode='Markdown'
    )


async def today_tasks_handler(query, client):
    """Show tasks due today"""
    result = client.get_tasks()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    today = datetime.now().date()
    
    today_tasks = [
        t for t in tasks 
        if t.get('due_date') and datetime.fromisoformat(t['due_date'].replace('Z', '+00:00')).date() == today
    ]
    
    if not today_tasks:
        await query.edit_message_text(
            "✅ No tasks due today!\n\n"
            "Enjoy your day! 🎉"
        )
        return
    
    text = f"⏰ **Tasks Due Today** ({len(today_tasks)})\n\n"
    for task in today_tasks:
        status = "✅" if task.get('is_complete') else "⭕"
        text += f"{status} {task['title']}\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


async def overdue_tasks_handler(query, client):
    """Show overdue tasks"""
    result = client.get_tasks()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    now = datetime.now()
    
    overdue = [
        t for t in tasks 
        if t.get('due_date') and not t.get('is_complete') 
        and datetime.fromisoformat(t['due_date'].replace('Z', '+00:00')) < now
    ]
    
    if not overdue:
        await query.edit_message_text(
            "✅ No overdue tasks!\n\n"
            "You're all caught up! 🎯"
        )
        return
    
    text = f"⚠️ **Overdue Tasks** ({len(overdue)})\n\n"
    for task in overdue:
        due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00'))
        days_overdue = (now - due_date).days
        text += f"⭕ {task['title']}\n"
        text += f"   📅 {days_overdue} days overdue\n\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


async def view_task_handler(query, client, task_id):
    """View task details"""
    result = client.get_tasks()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        await query.edit_message_text("❌ Task not found")
        return
    
    status = "✅ Completed" if task.get('is_complete') else "⭕ Pending"
    due_date = datetime.fromisoformat(task['due_date'].replace('Z', '+00:00')).strftime("%Y-%m-%d %H:%M")
    
    text = f"📋 **Task Details**\n\n"
    text += f"**Title:** {task['title']}\n"
    text += f"**Status:** {status}\n"
    text += f"**Due Date:** {due_date}\n"
    text += f"**Group:** {task.get('group', {}).get('name', 'N/A')}\n"
    
    await query.edit_message_text(
        text,
        reply_markup=get_task_actions_keyboard(task_id, task.get('is_complete', False)),
        parse_mode='Markdown'
    )


async def toggle_task_handler(query, client, task_id):
    """Toggle task completion"""
    # First get current status
    result = client.get_tasks()
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    tasks = result['data'].get('tasks', [])
    task = next((t for t in tasks if t['id'] == task_id), None)
    
    if not task:
        await query.edit_message_text("❌ Task not found")
        return
    
    # Toggle status
    new_status = not task.get('is_complete', False)
    result = client.toggle_task_completion(task_id, new_status)
    
    if result['success']:
        status_text = "completed" if new_status else "marked as incomplete"
        await query.edit_message_text(
            f"✅ Task {status_text} successfully!"
        )
    else:
        await query.edit_message_text(f"❌ Error: {result['error']}")


async def delete_task_handler(query, client, task_id):
    """Delete task"""
    await query.edit_message_text(
        "🗑️ Task deletion is not yet implemented.\n"
        "Please use the web interface to delete tasks."
    )


def get_task_conversation_handler():
    """Get task conversation handler"""
    return CommandHandler('tasks', task_menu)
