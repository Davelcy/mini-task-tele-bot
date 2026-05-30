import os
from dotenv import load_dotenv
from typing import List

load_dotenv()

# Bot Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not set in environment variables")

# Admin IDs
ADMIN_IDS: List[int] = list(map(int, os.getenv("ADMIN_IDS", "").split(",")))
if not ADMIN_IDS or ADMIN_IDS == [0]:
    raise ValueError("ADMIN_IDS not set or invalid in environment variables")

# Channel Configuration
REQUIRED_CHANNEL_ID = os.getenv("REQUIRED_CHANNEL_ID")
REQUIRED_CHANNEL_LINK = os.getenv("REQUIRED_CHANNEL_LINK")
TASK_UPDATE_CHANNEL_ID = os.getenv("TASK_UPDATE_CHANNEL_ID")
ADMIN_LOG_CHAT_ID = int(os.getenv("ADMIN_LOG_CHAT_ID", ADMIN_IDS[0]))

# Database
DATABASE_PATH = "bot_data.db"

# Referral Configuration
REFERRAL_REWARD = float(os.getenv("REFERRAL_REWARD", "5.0"))
REFERRAL_BONUS_THRESHOLD = int(os.getenv("REFERRAL_BONUS_THRESHOLD", "10"))
REFERRAL_BONUS_AMOUNT = float(os.getenv("REFERRAL_BONUS_AMOUNT", "50.0"))

# Messages
MESSAGES = {
    "not_joined": "You must join our channel first to use this bot.",
    "task_started": "Task started! Please upload a screenshot proving completion.",
    "screenshot_received": "Screenshot received! Waiting for admin approval.",
    "task_completed": "Task completed! You've earned {amount} {currency}.",
    "withdrawal_pending": "Your withdrawal request has been sent to admin.",
    "already_submitted": "You've already submitted for this task. Waiting for approval.",
}

# Timeouts
SUBMISSION_TIMEOUT = 300
ADMIN_APPROVAL_TIMEOUT = 86400 * 3