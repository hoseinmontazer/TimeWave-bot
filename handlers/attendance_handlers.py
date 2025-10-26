"""
Attendance management handlers
"""

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters
from datetime import datetime
from config import States
from utils.middleware import auth_middleware, get_api_client
from utils.keyboards import get_attendance_menu_keyboard, get_groups_keyboard, get_cancel_keyboard
from utils.database import db


@auth_middleware
async def attendance_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show attendance menu"""
    await update.message.reply_text(
        "⏰ **Attendance Management**\n\n"
        "What would you like to do?",
        reply_markup=get_attendance_menu_keyboard(),
        parse_mode='Markdown'
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle attendance button callbacks"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    
    if not db.is_authenticated(user_id):
        await query.edit_message_text("🔒 Please login first with /login")
        return
    
    client = get_api_client(user_id)
    
    if query.data == "att_clock_in":
        await clock_in_handler(query, context, client, user_id)
    elif query.data == "att_clock_out":
        await clock_out_handler(query, context, client, user_id)
    elif query.data == "att_view":
        await view_attendance_handler(query, context, client, user_id)
    elif query.data == "att_pending":
        await pending_requests_handler(query, context, client, user_id)
    elif query.data == "att_request":
        await request_modification_start(query, context, client, user_id)
    elif query.data.startswith("att_month_"):
        month = query.data.split("_", 2)[2]
        await view_month_attendance(query, client, user_id, month)
    elif query.data.startswith("att_detail_"):
        date = query.data.split("_", 2)[2]
        await view_day_detail(query, client, user_id, date)
    elif query.data.startswith("att_delete_"):
        parts = query.data.split("_")
        record_id = int(parts[2])
        date = parts[3]
        await delete_attendance_record(query, client, user_id, record_id, date)
    elif query.data == "att_req_new":
        await open_request_webapp(query, context, user_id)
    elif query.data == "att_req_existing":
        await show_existing_records_for_modification(query, context, client, user_id)
    elif query.data.startswith("att_req_date_"):
        date = query.data.split("_", 3)[3]
        await request_modification_for_date(query, context, client, user_id, date)
    elif query.data.startswith("att_req_modify_"):
        parts = query.data.split("_")
        record_id = int(parts[3])
        date = parts[4]
        await show_modification_instructions(query, record_id, date)
    elif query.data.startswith("group_clockin_"):
        group_id = int(query.data.split("_")[2])
        await process_clock_in(query, client, user_id, group_id)
    elif query.data.startswith("group_clockout_"):
        group_id = int(query.data.split("_")[2])
        await process_clock_out(query, client, user_id, group_id)
    elif query.data == "att_back":
        await query.edit_message_text(
            "⏰ **Attendance Management**\n\n"
            "What would you like to do?",
            reply_markup=get_attendance_menu_keyboard(),
            parse_mode='Markdown'
        )


async def clock_in_handler(query, context, client, user_id):
    """Handle clock in"""
    # Get user's groups
    result = client.get_groups()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    groups = result['data']
    
    if not groups:
        await query.edit_message_text(
            "❌ You're not a member of any group.\n"
            "Please join or create a group first with /groups"
        )
        return
    
    await query.edit_message_text(
        "🟢 **Clock In**\n\n"
        "Select a group to clock in:",
        reply_markup=get_groups_keyboard(groups, "clockin"),
        parse_mode='Markdown'
    )


async def process_clock_in(query, client, user_id, group_id):
    """Process clock in"""
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")
    
    result = client.clock_in(group_id, date, time)
    
    if result['success']:
        await query.edit_message_text(
            f"✅ **Clocked In Successfully!**\n\n"
            f"📅 Date: {date}\n"
            f"🕐 Time: {time}\n\n"
            f"Have a productive day! 💪",
            parse_mode='Markdown'
        )
    else:
        await query.edit_message_text(
            f"❌ Clock in failed: {result['error']}\n\n"
            f"Please try again or contact support."
        )


async def clock_out_handler(query, context, client, user_id):
    """Handle clock out"""
    result = client.get_groups()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    groups = result['data']
    
    if not groups:
        await query.edit_message_text(
            "❌ You're not a member of any group.\n"
            "Please join or create a group first with /groups"
        )
        return
    
    await query.edit_message_text(
        "🔴 **Clock Out**\n\n"
        "Select a group to clock out:",
        reply_markup=get_groups_keyboard(groups, "clockout"),
        parse_mode='Markdown'
    )


async def process_clock_out(query, client, user_id, group_id):
    """Process clock out"""
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")
    
    result = client.clock_out(group_id, date, time)
    
    if result['success']:
        await query.edit_message_text(
            f"✅ **Clocked Out Successfully!**\n\n"
            f"📅 Date: {date}\n"
            f"🕐 Time: {time}\n\n"
            f"Great work today! 🎉",
            parse_mode='Markdown'
        )
    else:
        await query.edit_message_text(
            f"❌ Clock out failed: {result['error']}\n\n"
            f"Please try again or contact support."
        )


async def view_attendance_handler(query, context, client, user_id):
    """View attendance records - show current month by default"""
    from datetime import datetime
    
    # Show current month by default
    current_month = datetime.now().strftime("%Y-%m")
    await view_month_attendance(query, client, user_id, current_month)


async def view_month_attendance(query, client, user_id, month):
    """View attendance for specific month"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    from datetime import datetime
    
    # Get user's groups first
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text(
            "❌ You need to be a member of a group.\n"
            "Join or create a group first!"
        )
        return
    
    group_id = groups_result['data'][0]['id']
    
    # Get attendance for the month
    result = client.get_attendance(group_id=group_id, month=month)
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    records = result['data']
    
    # Calculate previous and next month
    year, month_num = map(int, month.split('-'))
    
    # Previous month
    if month_num == 1:
        prev_month = f"{year-1}-12"
    else:
        prev_month = f"{year}-{month_num-1:02d}"
    
    # Next month
    if month_num == 12:
        next_month = f"{year+1}-01"
    else:
        next_month = f"{year}-{month_num+1:02d}"
    
    # Don't allow future months
    current_month = datetime.now().strftime("%Y-%m")
    if next_month > current_month:
        next_month = None
    
    # Format month display
    month_display = datetime.strptime(month, "%Y-%m").strftime("%B %Y")
    
    if not records:
        text = f"📋 **Attendance for {month_display}**\n\n"
        text += "❌ No attendance records for this month.\n\n"
        text += "Clock in to start tracking your attendance!"
        
        # Navigation buttons
        keyboard = []
        nav_row = []
        nav_row.append(InlineKeyboardButton("« Previous", callback_data=f"att_month_{prev_month}"))
        if next_month:
            nav_row.append(InlineKeyboardButton("Next »", callback_data=f"att_month_{next_month}"))
        keyboard.append(nav_row)
        keyboard.append([InlineKeyboardButton("« Back", callback_data="att_back")])
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
        return
    
    # Calculate totals
    total_days = len(records)
    total_hours = sum(
        float(r.get('total_hours', '0:0').replace(':', '.').split('.')[0]) +
        float(r.get('total_hours', '0:0').replace(':', '.').split('.')[1]) / 60
        for r in records if r.get('total_hours')
    )
    
    # Format records with clickable dates
    text = f"📋 **Attendance for {month_display}**\n\n"
    text += f"📊 Summary:\n"
    text += f"• Total Days: {total_days}\n"
    text += f"• Total Hours: {total_hours:.1f}h\n"
    text += f"• Avg Hours/Day: {(total_hours/total_days):.1f}h\n\n"
    text += "📅 Click a date to see details:\n"
    
    # Create keyboard with dates
    keyboard = []
    for record in records[:20]:  # Show up to 20 days
        date = record.get('date', 'N/A')
        total = record.get('total_hours', 'N/A')
        keyboard.append([
            InlineKeyboardButton(
                f"{date} - {total}",
                callback_data=f"att_detail_{date}"
            )
        ])
    
    # Navigation buttons
    nav_row = []
    nav_row.append(InlineKeyboardButton("« Previous", callback_data=f"att_month_{prev_month}"))
    if next_month:
        nav_row.append(InlineKeyboardButton("Next »", callback_data=f"att_month_{next_month}"))
    keyboard.append(nav_row)
    keyboard.append([InlineKeyboardButton("« Back", callback_data="att_back")])
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


async def view_day_detail(query, client, user_id, date):
    """View detailed attendance for specific day"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    # Get user's groups first
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text("❌ Error getting groups")
        return
    
    group_id = groups_result['data'][0]['id']
    
    # Get detailed attendance for the day
    result = client.get_attendance_detail(group_id=group_id, date=date)
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    records = result['data']
    
    if not records:
        await query.edit_message_text(f"❌ No details found for {date}")
        return
    
    # Format detailed view
    text = f"📅 **Attendance Details - {date}**\n\n"
    
    keyboard = []
    
    for i, record in enumerate(records):
        text += f"**Record {i+1}:**\n"
        text += f"🟢 Arrival: {record.get('arrival_time', 'N/A')}\n"
        text += f"🔴 Exit: {record.get('exit_time', 'N/A')}\n"
        
        # Calculate duration
        if record.get('arrival_time') and record.get('exit_time'):
            from datetime import datetime
            try:
                arrival = datetime.strptime(record['arrival_time'], "%H:%M:%S")
                exit_time = datetime.strptime(record['exit_time'], "%H:%M:%S")
                duration = exit_time - arrival
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                text += f"⏱️ Duration: {hours}h {minutes}m\n"
            except:
                pass
        
        record_id = record.get('id', 'N/A')
        text += f"🆔 ID: {record_id}\n"
        
        # Add delete button for each record
        if record_id != 'N/A':
            keyboard.append([
                InlineKeyboardButton(
                    f"🗑️ Delete Record {i+1}",
                    callback_data=f"att_delete_{record_id}_{date}"
                )
            ])
        
        text += "\n"
    
    keyboard.append([InlineKeyboardButton("« Back", callback_data=f"att_month_{date[:7]}")])
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


async def delete_attendance_record(query, client, user_id, record_id, date):
    """Delete an attendance record"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    # Get user's groups first
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text("❌ Error getting groups")
        return
    
    group_id = groups_result['data'][0]['id']
    month = date[:7]
    
    # Delete the record
    result = client.delete_attendance(record_id, group_id, month)
    
    if result['success']:
        await query.edit_message_text(
            f"✅ **Record Deleted**\n\n"
            f"Attendance record for {date} has been deleted successfully.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("« Back to Month", callback_data=f"att_month_{month}")
            ]]),
            parse_mode='Markdown'
        )
    else:
        await query.edit_message_text(
            f"❌ **Delete Failed**\n\n"
            f"Error: {result['error']}\n\n"
            f"Please try again or contact support.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("« Back", callback_data=f"att_detail_{date}")
            ]]),
            parse_mode='Markdown'
        )


async def pending_requests_handler(query, context, client, user_id):
    """View pending attendance requests"""
    result = client.get_attendance_requests()
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    requests = result['data']
    pending = [r for r in requests if r.get('status') == 'pending']
    
    if not pending:
        await query.edit_message_text(
            "✅ No pending requests.\n\n"
            "All your requests have been processed!"
        )
        return
    
    text = "⏳ **Pending Requests**\n\n"
    for req in pending:
        text += f"📅 Date: {req.get('created_at', 'N/A')[:10]}\n"
        text += f"🕐 Requested: {req.get('requested_arrival_time')} - {req.get('requested_exit_time')}\n"
        text += f"📝 Reason: {req.get('reason', 'N/A')}\n\n"
    
    await query.edit_message_text(text, parse_mode='Markdown')


def get_attendance_conversation_handler():
    """Get attendance conversation handler"""
    return CommandHandler('attendance', attendance_menu)



async def request_modification_start(query, context, client, user_id):
    """Start attendance modification request - allows creating new requests"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    # Get user's groups
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text(
            "❌ You need to be a member of a group.\n"
            "Join or create a group first!"
        )
        return
    
    # Show options: modify existing or create new request
    text = "📝 **Request Attendance Modification**\n\n"
    text += "You can:\n"
    text += "• Create a new attendance request for any date\n"
    text += "• Modify an existing attendance record\n\n"
    text += "Choose an option:"
    
    keyboard = [
        [InlineKeyboardButton("➕ Create New Request", callback_data="att_req_new")],
        [InlineKeyboardButton("📝 Modify Existing", callback_data="att_req_existing")],
        [InlineKeyboardButton("« Back", callback_data="att_back")]
    ]
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


async def request_modification_for_date(query, context, client, user_id, date):
    """Show records for date and allow modification request"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    # Get detailed records for the date
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text("❌ Error getting groups")
        return
    
    group_id = groups_result['data'][0]['id']
    
    result = client.get_attendance_detail(group_id=group_id, date=date)
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    records = result['data']
    
    if not records:
        await query.edit_message_text(f"❌ No records found for {date}")
        return
    
    # Show records and allow selection
    text = f"📝 **Request Modification - {date}**\n\n"
    text += "Select a record to modify:\n\n"
    
    keyboard = []
    
    for i, record in enumerate(records):
        arrival = record.get('arrival_time', 'N/A')
        exit_time = record.get('exit_time', 'N/A')
        record_id = record.get('id', 'N/A')
        
        text += f"**Record {i+1}:**\n"
        text += f"🟢 In: {arrival} | 🔴 Out: {exit_time}\n\n"
        
        if record_id != 'N/A':
            keyboard.append([
                InlineKeyboardButton(
                    f"Modify Record {i+1}",
                    callback_data=f"att_req_modify_{record_id}_{date}"
                )
            ])
    
    keyboard.append([InlineKeyboardButton("« Back", callback_data="att_request")])
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


# Note: The actual modification request creation would require a conversation handler
# to collect new times from the user. For now, we'll show a message about using
# the web interface or implementing a full conversation flow.

async def show_modification_instructions(query, record_id, date):
    """Show instructions for modification (placeholder)"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    
    text = f"📝 **Modification Request**\n\n"
    text += f"To request a modification for record #{record_id} on {date}:\n\n"
    text += "**Option 1: Delete and Re-clock**\n"
    text += "1. View the day details\n"
    text += "2. Delete the incorrect record\n"
    text += "3. Clock in/out with correct times\n\n"
    text += "**Option 2: Contact Admin**\n"
    text += "Contact your group admin to modify the record.\n\n"
    text += "**Coming Soon:**\n"
    text += "Direct modification requests through the bot!"
    
    keyboard = [
        [InlineKeyboardButton("View Day Details", callback_data=f"att_detail_{date}")],
        [InlineKeyboardButton("« Back", callback_data="att_request")]
    ]
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )



async def open_request_webapp(query, context, user_id):
    """Open Web App for creating attendance request"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
    import os
    
    # Get Web App URL from environment
    webapp_url = os.getenv('WEBAPP_URL')
    
    if not webapp_url:
        await query.edit_message_text(
            "❌ **Configuration Error**\n\n"
            "Web app URL is not configured.\n"
            "Please contact the administrator.",
            parse_mode='Markdown'
        )
        return
    
    keyboard = [
        [InlineKeyboardButton(
            "📝 Open Request Form",
            web_app=WebAppInfo(url=webapp_url)
        )],
        [InlineKeyboardButton("« Back", callback_data="att_request")]
    ]
    
    await query.edit_message_text(
        "➕ **Create Attendance Request**\n\n"
        "Click the button below to open the request form.\n"
        "Fill in the date, times, and reason, then submit!\n\n"
        "💡 The form will open in a new window.",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )


async def create_new_request_start(query, context, client, user_id):
    """Start creating a new attendance request"""
    # Store that we're in request creation mode
    context.user_data['creating_request'] = True
    context.user_data['request_user_id'] = user_id
    
    await query.edit_message_text(
        "➕ **Create Attendance Request**\n\n"
        "📅 Please enter the date:\n"
        "Format: YYYY-MM-DD\n"
        "Example: 2025-02-03\n\n"
        "Or send /cancel to cancel",
        parse_mode='Markdown'
    )
    
    from config import States
    return States.ATT_REQUEST_DATE


async def request_get_date(update, context):
    """Get date for attendance request"""
    from datetime import datetime
    
    date_text = update.message.text.strip()
    
    # Validate date format
    try:
        date_obj = datetime.strptime(date_text, "%Y-%m-%d")
        context.user_data['request_date'] = date_text
        
        await update.message.reply_text(
            f"✅ Date: {date_text}\n\n"
            "🟢 Now enter arrival time:\n"
            "Format: HH:MM:SS or HH:MM\n"
            "Example: 09:00:00 or 09:00\n\n"
            "Or send /cancel to cancel"
        )
        
        from config import States
        return States.ATT_REQUEST_ARRIVAL
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid date format!\n\n"
            "Please use: YYYY-MM-DD\n"
            "Example: 2025-02-03\n\n"
            "Try again or send /cancel"
        )
        from config import States
        return States.ATT_REQUEST_DATE


async def request_get_arrival(update, context):
    """Get arrival time for attendance request"""
    time_text = update.message.text.strip()
    
    # Add seconds if not provided
    if len(time_text) == 5:  # HH:MM format
        time_text += ":00"
    
    # Validate time format
    try:
        from datetime import datetime
        datetime.strptime(time_text, "%H:%M:%S")
        context.user_data['request_arrival'] = time_text
        
        await update.message.reply_text(
            f"✅ Arrival: {time_text}\n\n"
            "🔴 Now enter exit time:\n"
            "Format: HH:MM:SS or HH:MM\n"
            "Example: 17:30:00 or 17:30\n\n"
            "Or send /cancel to cancel"
        )
        
        from config import States
        return States.ATT_REQUEST_EXIT
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid time format!\n\n"
            "Please use: HH:MM:SS or HH:MM\n"
            "Example: 09:00:00 or 09:00\n\n"
            "Try again or send /cancel"
        )
        from config import States
        return States.ATT_REQUEST_ARRIVAL


async def request_get_exit(update, context):
    """Get exit time for attendance request"""
    time_text = update.message.text.strip()
    
    # Add seconds if not provided
    if len(time_text) == 5:  # HH:MM format
        time_text += ":00"
    
    # Validate time format
    try:
        from datetime import datetime
        datetime.strptime(time_text, "%H:%M:%S")
        context.user_data['request_exit'] = time_text
        
        await update.message.reply_text(
            f"✅ Exit: {time_text}\n\n"
            "📝 Finally, enter the reason for this request:\n"
            "Example: Forgot to clock in\n\n"
            "Or send /cancel to cancel"
        )
        
        from config import States
        return States.ATT_REQUEST_REASON
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid time format!\n\n"
            "Please use: HH:MM:SS or HH:MM\n"
            "Example: 17:30:00 or 17:30\n\n"
            "Try again or send /cancel"
        )
        from config import States
        return States.ATT_REQUEST_EXIT


async def request_get_reason(update, context):
    """Get reason and submit the request"""
    from utils.middleware import get_api_client
    from utils.keyboards import get_main_menu_keyboard
    from telegram.ext import ConversationHandler
    
    reason = update.message.text.strip()
    
    if len(reason) < 5:
        await update.message.reply_text(
            "❌ Reason is too short!\n\n"
            "Please provide a meaningful reason (at least 5 characters).\n\n"
            "Try again or send /cancel"
        )
        from config import States
        return States.ATT_REQUEST_REASON
    
    # Get user data
    user_id = update.effective_user.id
    date = context.user_data.get('request_date')
    arrival = context.user_data.get('request_arrival')
    exit_time = context.user_data.get('request_exit')
    
    # Get user's group
    client = get_api_client(user_id)
    groups_result = client.get_groups()
    
    if not groups_result['success'] or not groups_result['data']:
        await update.message.reply_text(
            "❌ Error: You need to be a member of a group.",
            reply_markup=get_main_menu_keyboard()
        )
        context.user_data.clear()
        return ConversationHandler.END
    
    group_id = groups_result['data'][0]['id']
    
    # Submit the request
    await update.message.reply_text("🔄 Submitting your request...")
    
    result = client.create_attendance_request(
        group_id=group_id,
        attendance_id=None,  # No existing attendance
        arrival_time=arrival,
        exit_time=exit_time,
        reason=reason,
        date=date
    )
    
    if result['success']:
        await update.message.reply_text(
            "✅ **Request Submitted Successfully!**\n\n"
            f"📅 Date: {date}\n"
            f"🟢 Arrival: {arrival}\n"
            f"🔴 Exit: {exit_time}\n"
            f"📝 Reason: {reason}\n\n"
            "Your request has been sent for approval.\n"
            "You'll be notified once it's reviewed.",
            reply_markup=get_main_menu_keyboard(),
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            f"❌ **Request Failed**\n\n"
            f"Error: {result['error']}\n\n"
            "Please try again or contact support.",
            reply_markup=get_main_menu_keyboard()
        )
    
    # Clear user data
    context.user_data.clear()
    return ConversationHandler.END


async def show_existing_records_for_modification(query, context, client, user_id):
    """Show existing records to modify"""
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    from datetime import datetime
    
    # Get current month attendance
    groups_result = client.get_groups()
    if not groups_result['success'] or not groups_result['data']:
        await query.edit_message_text("❌ Error getting groups")
        return
    
    group_id = groups_result['data'][0]['id']
    current_month = datetime.now().strftime("%Y-%m")
    
    result = client.get_attendance(group_id=group_id, month=current_month)
    
    if not result['success']:
        await query.edit_message_text(f"❌ Error: {result['error']}")
        return
    
    records = result['data']
    
    if not records:
        text = "📋 **No Records Found**\n\n"
        text += "You don't have any attendance records for this month.\n\n"
        text += "💡 Use **Create New Request** to add a missing attendance record."
        
        keyboard = [
            [InlineKeyboardButton("➕ Create New Request", callback_data="att_req_new")],
            [InlineKeyboardButton("« Back", callback_data="att_request")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
        return
    
    # Show dates to select from
    text = "📝 **Modify Existing Record**\n\n"
    text += "Select a date to modify:\n"
    
    keyboard = []
    for record in records[:15]:  # Show up to 15 recent days
        date = record.get('date', 'N/A')
        total = record.get('total_hours', 'N/A')
        keyboard.append([
            InlineKeyboardButton(
                f"{date} - {total}",
                callback_data=f"att_req_date_{date}"
            )
        ])
    
    keyboard.append([InlineKeyboardButton("« Back", callback_data="att_request")])
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )



async def start_request_conversation(update, context):
    """Entry point for attendance request conversation"""
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "➕ **Create Attendance Request**\n\n"
        "📅 Please enter the date:\n"
        "Format: YYYY-MM-DD\n"
        "Example: 2025-02-03\n\n"
        "Or send /cancel to cancel",
        parse_mode='Markdown'
    )
    from config import States
    return States.ATT_REQUEST_DATE


def get_request_conversation_handler():
    """Get attendance request conversation handler"""
    from telegram.ext import ConversationHandler, MessageHandler, CallbackQueryHandler, filters, CommandHandler
    from config import States
    from handlers.start_handler import cancel
    
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(start_request_conversation, pattern="^att_req_new$")],
        states={
            States.ATT_REQUEST_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, request_get_date)],
            States.ATT_REQUEST_ARRIVAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, request_get_arrival)],
            States.ATT_REQUEST_EXIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, request_get_exit)],
            States.ATT_REQUEST_REASON: [MessageHandler(filters.TEXT & ~filters.COMMAND, request_get_reason)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
        per_message=False,
    )
