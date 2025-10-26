"""
Configuration settings for TimeWave Telegram Bot
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Token
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

# TimeWave API Configuration
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000/api')

# Remove trailing slash if present
API_BASE_URL = API_BASE_URL.rstrip('/')

# API Endpoints
ENDPOINTS = {
    'register': f'{API_BASE_URL}/auth/users/',
    'login': f'{API_BASE_URL}/auth/jwt/create/',
    'refresh': f'{API_BASE_URL}/auth/jwt/refresh/',
    'attendance_list': f'{API_BASE_URL}/attendances/attendance/',
    'attendance_create': f'{API_BASE_URL}/attendances/attendance/',
    'attendance_requests': f'{API_BASE_URL}/attendances/attendance-requests/',
    'groups': f'{API_BASE_URL}/groups/group/',
    'group_details': f'{API_BASE_URL}/groups/{{id}}/details/',
    'tasks_list': f'{API_BASE_URL}/tasks/list/',
    'tasks_create': f'{API_BASE_URL}/tasks/add/',
    'tasks_complete': f'{API_BASE_URL}/tasks/{{id}}/complete/',
    'dashboard': f'{API_BASE_URL}/dashboard/overview/',
    'monthly_report': f'{API_BASE_URL}/reports/monthly/',
    'profile': f'{API_BASE_URL}/profiles/me/',
    'notifications': f'{API_BASE_URL}/notifications/',
}

# Conversation states
class States:
    # Auth states
    AUTH_EMAIL = 1
    AUTH_PASSWORD = 2
    AUTH_REGISTER_USERNAME = 3
    AUTH_REGISTER_FIRSTNAME = 4
    AUTH_REGISTER_LASTNAME = 5
    AUTH_REGISTER_PASSWORD = 6
    AUTH_REGISTER_CONFIRM = 7
    
    # Attendance states
    ATT_SELECT_GROUP = 10
    ATT_SELECT_ACTION = 11
    ATT_CLOCK_IN = 12
    ATT_CLOCK_OUT = 13
    ATT_REQUEST_DATE = 14
    ATT_REQUEST_ARRIVAL = 15
    ATT_REQUEST_EXIT = 16
    ATT_REQUEST_REASON = 17
    
    # Task states
    TASK_SELECT_ACTION = 20
    TASK_TITLE = 21
    TASK_DUE_DATE = 22
    TASK_GROUP = 23
    TASK_SELECT = 24
    
    # Group states
    GROUP_SELECT = 30
    GROUP_NAME = 31
    GROUP_DESCRIPTION = 32
    GROUP_ADD_MEMBER = 33
    
    # Report states
    REPORT_SELECT_TYPE = 40
    REPORT_SELECT_MONTH = 41
    REPORT_SELECT_GROUP = 42

# Session timeout (in seconds)
SESSION_TIMEOUT = 3600  # 1 hour

# Database file for storing user sessions
DB_FILE = 'user_sessions.db'
