"""
Keyboard layouts for Telegram bot
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup


def get_main_menu_keyboard():
    """Main menu keyboard"""
    keyboard = [
        ['📊 Dashboard', '⏰ Attendance'],
        ['✅ Tasks', '📈 Reports'],
        ['🔔 Notifications', '⚙️ Settings']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_settings_menu_keyboard():
    """Settings menu keyboard"""
    keyboard = [
        ['👤 Profile', '👥 Groups'],
        ['❓ Help', '🔙 Back to Menu']
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_attendance_menu_keyboard():
    """Attendance menu keyboard - Full width 2 column layout"""
    keyboard = [
        [
            InlineKeyboardButton("🟢 Clock In          ", callback_data="att_clock_in"),
            InlineKeyboardButton("🔴 Clock Out         ", callback_data="att_clock_out")
        ],
        [
            InlineKeyboardButton("📋 View Records      ", callback_data="att_view"),
            InlineKeyboardButton("⏳ Pending Requests  ", callback_data="att_pending")
        ],
        [
            InlineKeyboardButton("📝 Request Modify    ", callback_data="att_request"),
            InlineKeyboardButton("« Back to Menu       ", callback_data="att_back")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_task_menu_keyboard():
    """Task menu keyboard - 2 column layout"""
    keyboard = [
        [
            InlineKeyboardButton("➕ Create", callback_data="task_create"),
            InlineKeyboardButton("📋 My Tasks", callback_data="task_list")
        ],
        [
            InlineKeyboardButton("⏰ Due Today", callback_data="task_today"),
            InlineKeyboardButton("⚠️ Overdue", callback_data="task_overdue")
        ],
        [InlineKeyboardButton("« Back", callback_data="task_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_group_menu_keyboard():
    """Group menu keyboard - 2 column layout"""
    keyboard = [
        [
            InlineKeyboardButton("📋 My Groups", callback_data="group_list"),
            InlineKeyboardButton("👥 Members", callback_data="group_members")
        ],
        [InlineKeyboardButton("➕ Create Group", callback_data="group_create")],
        [InlineKeyboardButton("« Back", callback_data="group_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_report_menu_keyboard():
    """Report menu keyboard - 2 column layout"""
    keyboard = [
        [
            InlineKeyboardButton("📊 Monthly", callback_data="report_monthly"),
            InlineKeyboardButton("📈 Trends", callback_data="report_trends")
        ],
        [InlineKeyboardButton("✅ Task Summary", callback_data="report_tasks")],
        [InlineKeyboardButton("« Back", callback_data="report_back")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_cancel_keyboard():
    """Cancel keyboard"""
    keyboard = [[InlineKeyboardButton("❌ Cancel", callback_data="cancel")]]
    return InlineKeyboardMarkup(keyboard)


def get_yes_no_keyboard(prefix: str):
    """Yes/No confirmation keyboard"""
    keyboard = [
        [
            InlineKeyboardButton("✅ Yes", callback_data=f"{prefix}_yes"),
            InlineKeyboardButton("❌ No", callback_data=f"{prefix}_no")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_groups_keyboard(groups: list, prefix: str = "select"):
    """Dynamic groups keyboard"""
    keyboard = []
    for group in groups:
        keyboard.append([
            InlineKeyboardButton(
                f"👥 {group['name']}", 
                callback_data=f"group_{prefix}_{group['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton("« Back", callback_data="group_back")])
    return InlineKeyboardMarkup(keyboard)


def get_tasks_keyboard(tasks: list):
    """Dynamic tasks keyboard"""
    keyboard = []
    for task in tasks:
        status = "✅" if task.get('is_complete') else "⭕"
        keyboard.append([
            InlineKeyboardButton(
                f"{status} {task['title'][:30]}", 
                callback_data=f"task_view_{task['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton("« Back", callback_data="task_back")])
    return InlineKeyboardMarkup(keyboard)


def get_task_actions_keyboard(task_id: int, is_complete: bool):
    """Task action buttons"""
    complete_text = "Mark Incomplete" if is_complete else "Mark Complete"
    keyboard = [
        [InlineKeyboardButton(f"{'❌' if is_complete else '✅'} {complete_text}", 
                            callback_data=f"task_toggle_{task_id}")],
        [InlineKeyboardButton("🗑️ Delete", callback_data=f"task_delete_{task_id}")],
        [InlineKeyboardButton("« Back", callback_data="task_list")]
    ]
    return InlineKeyboardMarkup(keyboard)
