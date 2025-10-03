import secrets
import string
from datetime import datetime, timedelta

def generate_api_key(length=32):
    """Generate a secure API key"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def validate_sensor_data(sensor_type, value):
    """Validate sensor data based on type"""
    try:
        value = float(value)
    except (ValueError, TypeError):
        return False, "Value must be a number"
    
    ranges = {
        'temperature': (-50, 100),
        'humidity': (0, 100),
        'pressure': (300, 1100),
        'co2': (0, 5000),
        'light': (0, 100000)
    }
    
    if sensor_type in ranges:
        min_val, max_val = ranges[sensor_type]
        if not min_val <= value <= max_val:
            return False, f"Value out of range for {sensor_type}"
    
    return True, "Valid"

def format_timestamp(timestamp):
    """Format timestamp for display"""
    if isinstance(timestamp, str):
        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    
    now = datetime.utcnow()
    diff = now - timestamp
    
    if diff < timedelta(minutes=1):
        return "Just now"
    elif diff < timedelta(hours=1):
        minutes = int(diff.total_seconds() / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif diff < timedelta(days=1):
        hours = int(diff.total_seconds() / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    else:
        days = diff.days
        return f"{days} day{'s' if days != 1 else ''} ago"