"""
Middleware for authentication and authorization
"""

from functools import wraps
from telegram import Update
from telegram.ext import ContextTypes
from utils.database import db
from utils.api_client import APIClient


def auth_middleware(func):
    """Decorator to check if user is authenticated"""
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        
        if not db.is_authenticated(user_id):
            await update.message.reply_text(
                "🔒 You need to login first!\n"
                "Use /login to authenticate."
            )
            return
        
        # Add session to context for easy access
        context.user_data['session'] = db.get_session(user_id)
        return await func(update, context, *args, **kwargs)
    
    return wrapper


def get_api_client(telegram_id: int) -> APIClient:
    """Get API client with user's access token"""
    session = db.get_session(telegram_id)
    if session:
        return APIClient(session['access_token'])
    return APIClient()
