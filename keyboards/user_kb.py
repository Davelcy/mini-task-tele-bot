from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

class UserKeyboard:
    @staticmethod
    def join_channel_keyboard(channel_link: str) -> InlineKeyboardMarkup:
        """Join channel button."""
        buttons = [
            [InlineKeyboardButton("📢 Join Channel", url=channel_link)],
            [InlineKeyboardButton("✅ Check Again", callback_data="check_membership")]
        ]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def tasks_menu(tasks: list) -> InlineKeyboardMarkup:
        """Display available tasks."""
        buttons = []
        for task in tasks:
            task_id = task[0]
            description = task[1][:20] + "..." if len(task[1]) > 20 else task[1]
            price = task[2]
            currency = task[3]
            buttons.append([InlineKeyboardButton(f"{description} - {price} {currency}", callback_data=f"task_{task_id}")])
        buttons.append([InlineKeyboardButton("🔄 Refresh", callback_data="refresh_tasks")])
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def task_details_keyboard(task_id: int) -> InlineKeyboardMarkup:
        """Task details with start button."""
        buttons = [
            [InlineKeyboardButton("🚀 Start Task", callback_data=f"start_task_{task_id}")],
            [InlineKeyboardButton("⬅️ Back", callback_data="back_to_tasks")]
        ]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def main_menu() -> ReplyKeyboardMarkup:
        """User main menu."""
        buttons = [
            [KeyboardButton("📋 Available Tasks"), KeyboardButton("💰 Balance")],
            [KeyboardButton("💳 Withdraw"), KeyboardButton("📊 My Tasks")],
            [KeyboardButton("🎁 Referral Program"), KeyboardButton("ℹ️ Help")]
        ]
        return ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=False)

    @staticmethod
    def referral_menu() -> InlineKeyboardMarkup:
        """Referral program menu."""
        buttons = [
            [InlineKeyboardButton("📋 My Referrals", callback_data="my_referrals")],
            [InlineKeyboardButton("📊 My Stats", callback_data="referral_stats_user")],
            [InlineKeyboardButton("👥 Top Referrers", callback_data="top_referrers")],
            [InlineKeyboardButton("ℹ️ How It Works", callback_data="referral_info")]
        ]
        return InlineKeyboardMarkup(buttons)