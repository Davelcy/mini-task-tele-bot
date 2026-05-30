from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

class AdminKeyboard:
    @staticmethod
    def main_menu() -> ReplyKeyboardMarkup:
        """Admin main menu."""
        buttons = [
            [KeyboardButton("➕ New Task")],
            [KeyboardButton("📋 Pending Approvals"), KeyboardButton("💰 Withdrawals")],
            [KeyboardButton("📢 Broadcast"), KeyboardButton("📊 Export Data")],
            [KeyboardButton("🎁 Referral Settings"), KeyboardButton("👥 Referral Stats")],
            [KeyboardButton("❌ Close Menu")]
        ]
        return ReplyKeyboardMarkup(buttons, resize_keyboard=True, one_time_keyboard=False)

    @staticmethod
    def task_creation_keyboard() -> InlineKeyboardMarkup:
        """Inline keyboard for task creation steps."""
        buttons = [[InlineKeyboardButton("Cancel", callback_data="cancel_task_creation")]]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def pending_approvals_menu(submissions: list) -> InlineKeyboardMarkup:
        """Display pending submissions."""
        buttons = []
        for submission in submissions:
            submission_id = submission[0]
            buttons.append([InlineKeyboardButton(f"Sub #{submission_id}", callback_data=f"view_sub_{submission_id}")])
        buttons.append([InlineKeyboardButton("Back", callback_data="admin_back")])
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def submission_approval_keyboard(submission_id: int) -> InlineKeyboardMarkup:
        """Approve/reject submission."""
        buttons = [
            [
                InlineKeyboardButton("✅ Approve", callback_data=f"approve_sub_{submission_id}"),
                InlineKeyboardButton("❌ Reject", callback_data=f"reject_sub_{submission_id}")
            ],
            [InlineKeyboardButton("Back", callback_data="admin_back")]
        ]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def withdrawals_menu(withdrawals: list) -> InlineKeyboardMarkup:
        """Display pending withdrawals."""
        buttons = []
        for withdrawal in withdrawals:
            withdrawal_id = withdrawal[0]
            buttons.append([InlineKeyboardButton(f"Withdrawal #{withdrawal_id}", callback_data=f"view_withdrawal_{withdrawal_id}")])
        buttons.append([InlineKeyboardButton("Back", callback_data="admin_back")])
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def withdrawal_action_keyboard(withdrawal_id: int) -> InlineKeyboardMarkup:
        """Process withdrawal."""
        buttons = [
            [
                InlineKeyboardButton("✅ Mark as Paid", callback_data=f"pay_withdrawal_{withdrawal_id}"),
                InlineKeyboardButton("❌ Reject", callback_data=f"reject_withdrawal_{withdrawal_id}")
            ],
            [InlineKeyboardButton("Back", callback_data="admin_back")]
        ]
        return InlineKeyboardMarkup(buttons)

    @staticmethod
    def referral_settings_keyboard() -> InlineKeyboardMarkup:
        """Referral settings menu."""
        buttons = [
            [InlineKeyboardButton("💵 Set Reward Amount", callback_data="set_referral_reward")],
            [InlineKeyboardButton("👥 View Top Referrers", callback_data="view_top_referrers")],
            [InlineKeyboardButton("📊 Referral Statistics", callback_data="referral_stats_admin")],
            [InlineKeyboardButton("Back", callback_data="admin_back")]
        ]
        return InlineKeyboardMarkup(buttons)