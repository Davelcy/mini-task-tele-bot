from datetime import datetime

async def check_channel_membership(context, user_id: int, channel_id: str) -> bool:
    """Check if user is member of required channel."""
    try:
        member = await context.bot.get_chat_member(channel_id, user_id)
        return member.status in ['creator', 'administrator', 'member', 'restricted']
    except Exception as e:
        print(f"Error checking membership: {e}")
        return False

def format_date(timestamp) -> str:
    """Format timestamp."""
    if isinstance(timestamp, str):
        return timestamp
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")

def format_task_info(task: tuple) -> str:
    """Format task details."""
    task_id, description, price, currency, status = task
    return f"""
🎯 *Task #{task_id}*
📝 {description}
💵 *Price:* {price} {currency}
✅ *Status:* {status.capitalize()}
"""

def format_submission_info(submission: tuple, user_info, task_info: tuple) -> str:
    """Format submission for admin review."""
    submission_id, user_id, task_id, files, status = submission
    user_username = user_info[1] if user_info else "Unknown"
    
    return f"""
📸 *Submission #{submission_id}*
👤 *User:* @{user_username} (ID: {user_id})
📋 *Task:* {task_info[1]}
💵 *Amount:* {task_info[2]} {task_info[3]}
📁 *Screenshots:* {len(files.split(',')) if files else 0} file(s)
"""

def format_withdrawal_info(withdrawal: tuple, user_info) -> str:
    """Format withdrawal request for admin."""
    withdrawal_id, user_id, amount, details, status = withdrawal
    user_username = user_info[1] if user_info else "Unknown"
    
    return f"""
💸 *Withdrawal #{withdrawal_id}*
👤 *User:* @{user_username} (ID: {user_id})
💰 *Amount:* {amount}
📍 *Details:* {details}
⏰ *Status:* {status.capitalize()}
"""

def log_action(user_id: int, action: str, details: str = ""):
    """Log actions."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_msg = f"[{timestamp}] User {user_id}: {action}"
    if details:
        log_msg += f" - {details}"
    print(log_msg)