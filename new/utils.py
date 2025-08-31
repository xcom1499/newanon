import re
from typing import Optional
from datetime import datetime, timedelta

def validate_telegram_username(username: str) -> bool:
    """Validate Telegram username format"""
    if not username:
        return False
    # Username should be 5-32 characters, alphanumeric and underscores only
    pattern = r'^[a-zA-Z0-9_]{5,32}$'
    return bool(re.match(pattern, username))

def validate_channel_link(link: str) -> Optional[str]:
    """Extract channel ID from Telegram channel link"""
    patterns = [
        r't\.me/([a-zA-Z0-9_]+)',
        r'telegram\.me/([a-zA-Z0-9_]+)',
        r'@([a-zA-Z0-9_]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, link)
        if match:
            return match.group(1)
    return None

def format_time_ago(timestamp: datetime) -> str:
    """Format timestamp as 'time ago' string"""
    now = datetime.now()
    diff = now - timestamp
    
    if diff.days > 0:
        return f"{diff.days} дн. назад"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} ч. назад"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} мин. назад"
    else:
        return "только что"

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def generate_referral_code() -> str:
    """Generate unique referral code"""
    import uuid
    return str(uuid.uuid4())[:8].upper()

def is_valid_user_id(user_id: str) -> bool:
    """Check if string is valid Telegram user ID"""
    try:
        uid = int(user_id)
        return uid > 0
    except ValueError:
        return False

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations"""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    return filename

def format_number(num: int) -> str:
    """Format number with thousands separator"""
    return f"{num:,}".replace(",", " ")

def get_user_display_name(user) -> str:
    """Get user display name from Telegram user object"""
    if user.first_name:
        if user.last_name:
            return f"{user.first_name} {user.last_name}"
        return user.first_name
    elif user.username:
        return f"@{user.username}"
    else:
        return f"User{user.id}"
