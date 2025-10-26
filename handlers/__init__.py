"""
Handlers package for TimeWave Telegram Bot
"""

from . import (
    auth_handlers,
    attendance_handlers,
    task_handlers,
    group_handlers,
    report_handlers,
    profile_handlers,
    menu_handlers,
    start_handler
)

__all__ = [
    'auth_handlers',
    'attendance_handlers',
    'task_handlers',
    'group_handlers',
    'report_handlers',
    'profile_handlers',
    'menu_handlers',
    'start_handler'
]
