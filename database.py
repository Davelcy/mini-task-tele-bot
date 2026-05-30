import aiosqlite
from datetime import datetime
from config import DATABASE_PATH
from typing import Optional, List, Tuple

class Database:
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path

    async def init(self):
        """Initialize database and create tables."""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    balance REAL DEFAULT 0.0,
                    joined_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    referrer_id INTEGER,
                    referral_count INTEGER DEFAULT 0,
                    referral_earnings REAL DEFAULT 0.0,
                    FOREIGN KEY(referrer_id) REFERENCES users(user_id)
                )
            """)

            # Tasks table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    price REAL NOT NULL,
                    currency TEXT DEFAULT 'coins',
                    status TEXT DEFAULT 'active',
                    created_by INTEGER,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(created_by) REFERENCES users(user_id)
                )
            """)

            # Submissions table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS submissions (
                    submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    task_id INTEGER NOT NULL,
                    screenshot_file_ids TEXT,
                    status TEXT DEFAULT 'pending',
                    admin_notes TEXT,
                    submitted_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    reviewed_date TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(user_id),
                    FOREIGN KEY(task_id) REFERENCES tasks(task_id),
                    UNIQUE(user_id, task_id)
                )
            """)

            # Withdrawals table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS withdrawals (
                    withdrawal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    details TEXT,
                    status TEXT DEFAULT 'pending',
                    requested_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed_date TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
            """)

            # Referrals table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS referrals (
                    referral_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    referrer_id INTEGER NOT NULL,
                    referred_user_id INTEGER NOT NULL,
                    reward_given BOOLEAN DEFAULT 0,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(referrer_id) REFERENCES users(user_id),
                    FOREIGN KEY(referred_user_id) REFERENCES users(user_id),
                    UNIQUE(referrer_id, referred_user_id)
                )
            """)

            # Referral settings table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS referral_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_key TEXT UNIQUE,
                    setting_value TEXT,
                    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            await db.commit()

    async def add_user(self, user_id: int, username: Optional[str] = None, referrer_id: Optional[int] = None) -> bool:
        """Add or update user."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
                existing = await cursor.fetchone()
                
                if existing:
                    if username:
                        await db.execute("UPDATE users SET username = ? WHERE user_id = ?", (username, user_id))
                else:
                    await db.execute(
                        "INSERT INTO users (user_id, username, referrer_id) VALUES (?, ?, ?)",
                        (user_id, username, referrer_id)
                    )
                
                await db.commit()
            return True
        except Exception as e:
            print(f"Error adding user: {e}")
            return False

    async def get_user(self, user_id: int) -> Optional[Tuple]:
        """Get user info."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT user_id, username, balance, joined_date, referral_count, referral_earnings FROM users WHERE user_id = ?",
                (user_id,)
            )
            return await cursor.fetchone()

    async def get_user_balance(self, user_id: int) -> float:
        """Get user balance."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
            result = await cursor.fetchone()
            return result[0] if result else 0.0

    async def update_balance(self, user_id: int, amount: float, add: bool = True) -> bool:
        """Add or subtract from user balance."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                if add:
                    await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
                else:
                    await db.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, user_id))
                await db.commit()
            return True
        except Exception as e:
            print(f"Error updating balance: {e}")
            return False

    async def add_referral(self, referrer_id: int, referred_user_id: int) -> bool:
        """Record referral."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "INSERT OR IGNORE INTO referrals (referrer_id, referred_user_id) VALUES (?, ?)",
                    (referrer_id, referred_user_id)
                )
                await db.execute(
                    "UPDATE users SET referral_count = referral_count + 1 WHERE user_id = ?",
                    (referrer_id,)
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error adding referral: {e}")
            return False

    async def get_referral_reward(self, setting_key: str = "referral_reward") -> float:
        """Get referral reward amount."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT setting_value FROM referral_settings WHERE setting_key = ?",
                (setting_key,)
            )
            result = await cursor.fetchone()
            return float(result[0]) if result else 5.0

    async def set_referral_reward(self, amount: float) -> bool:
        """Set referral reward amount (admin only)."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "INSERT OR REPLACE INTO referral_settings (setting_key, setting_value) VALUES (?, ?)",
                    ("referral_reward", str(amount))
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error setting referral reward: {e}")
            return False

    async def give_referral_reward(self, referrer_id: int, referred_user_id: int) -> bool:
        """Give referral reward to referrer."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                reward = await self.get_referral_reward()
                await db.execute(
                    "UPDATE users SET referral_earnings = referral_earnings + ?, balance = balance + ? WHERE user_id = ?",
                    (reward, reward, referrer_id)
                )
                await db.execute(
                    "UPDATE referrals SET reward_given = 1 WHERE referrer_id = ? AND referred_user_id = ?",
                    (referrer_id, referred_user_id)
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error giving referral reward: {e}")
            return False

    async def get_user_referrals(self, user_id: int) -> List[Tuple]:
        """Get all referrals made by user."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT r.referral_id, u.username, u.user_id, r.reward_given, r.created_date
                FROM referrals r
                JOIN users u ON r.referred_user_id = u.user_id
                WHERE r.referrer_id = ?
                ORDER BY r.created_date DESC
                """,
                (user_id,)
            )
            return await cursor.fetchall()

    async def check_referral_exists(self, referrer_id: int, referred_user_id: int) -> bool:
        """Check if referral already exists."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT referral_id FROM referrals WHERE referrer_id = ? AND referred_user_id = ?",
                (referrer_id, referred_user_id)
            )
            return await cursor.fetchone() is not None

    async def get_top_referrers(self, limit: int = 10) -> List[Tuple]:
        """Get top referrers by referral count."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT user_id, username, referral_count, referral_earnings FROM users WHERE referral_count > 0 ORDER BY referral_count DESC LIMIT ?",
                (limit,)
            )
            return await cursor.fetchall()

    async def get_referral_stats(self, user_id: int) -> Tuple:
        """Get referral statistics for user."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT 
                    COUNT(*) as total_referrals,
                    SUM(CASE WHEN reward_given = 1 THEN 1 ELSE 0 END) as rewarded,
                    SUM(CASE WHEN reward_given = 0 THEN 1 ELSE 0 END) as pending
                FROM referrals
                WHERE referrer_id = ?
                """,
                (user_id,)
            )
            result = await cursor.fetchone()
            return result if result else (0, 0, 0)

    async def add_task(self, description: str, price: float, currency: str = "coins", admin_id: int = None) -> Optional[int]:
        """Create a new task."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "INSERT INTO tasks (description, price, currency, created_by) VALUES (?, ?, ?, ?)",
                    (description, price, currency, admin_id)
                )
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error adding task: {e}")
            return None

    async def get_tasks(self, active_only: bool = True) -> List[Tuple]:
        """Get all tasks."""
        query = "SELECT task_id, description, price, currency, status, created_date FROM tasks"
        if active_only:
            query += " WHERE status = 'active'"
        query += " ORDER BY created_date DESC"
        
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(query)
            return await cursor.fetchall()

    async def get_task(self, task_id: int) -> Optional[Tuple]:
        """Get task details."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT task_id, description, price, currency, status FROM tasks WHERE task_id = ?",
                (task_id,)
            )
            return await cursor.fetchone()

    async def update_task(self, task_id: int, description: str = None, price: float = None, status: str = None) -> bool:
        """Update task."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                updates = []
                params = []
                
                if description is not None:
                    updates.append("description = ?")
                    params.append(description)
                if price is not None:
                    updates.append("price = ?")
                    params.append(price)
                if status is not None:
                    updates.append("status = ?")
                    params.append(status)
                
                if not updates:
                    return False
                
                params.append(task_id)
                query = f"UPDATE tasks SET {', '.join(updates)} WHERE task_id = ?"
                await db.execute(query, params)
                await db.commit()
            return True
        except Exception as e:
            print(f"Error updating task: {e}")
            return False

    async def delete_task(self, task_id: int) -> bool:
        """Delete task."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))
                await db.commit()
            return True
        except Exception as e:
            print(f"Error deleting task: {e}")
            return False

    async def check_existing_submission(self, user_id: int, task_id: int) -> Optional[Tuple]:
        """Check if user already submitted for a task."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT submission_id, status FROM submissions WHERE user_id = ? AND task_id = ?",
                (user_id, task_id)
            )
            return await cursor.fetchone()

    async def add_submission(self, user_id: int, task_id: int, screenshot_file_ids: str) -> Optional[int]:
        """Add submission."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "INSERT INTO submissions (user_id, task_id, screenshot_file_ids) VALUES (?, ?, ?)",
                    (user_id, task_id, screenshot_file_ids)
                )
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error adding submission: {e}")
            return None

    async def get_pending_submissions(self) -> List[Tuple]:
        """Get all pending submissions."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT submission_id, user_id, task_id, screenshot_file_ids, submitted_date
                FROM submissions WHERE status = 'pending'
                ORDER BY submitted_date ASC
                """
            )
            return await cursor.fetchall()

    async def get_submission(self, submission_id: int) -> Optional[Tuple]:
        """Get submission details."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT submission_id, user_id, task_id, screenshot_file_ids, status FROM submissions WHERE submission_id = ?",
                (submission_id,)
            )
            return await cursor.fetchone()

    async def approve_submission(self, submission_id: int, admin_notes: str = None) -> bool:
        """Approve submission."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "UPDATE submissions SET status = 'approved', admin_notes = ?, reviewed_date = CURRENT_TIMESTAMP WHERE submission_id = ?",
                    (admin_notes, submission_id)
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error approving submission: {e}")
            return False

    async def reject_submission(self, submission_id: int, admin_notes: str = None) -> bool:
        """Reject submission."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute(
                    "UPDATE submissions SET status = 'rejected', admin_notes = ?, reviewed_date = CURRENT_TIMESTAMP WHERE submission_id = ?",
                    (admin_notes, submission_id)
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error rejecting submission: {e}")
            return False

    async def add_withdrawal(self, user_id: int, amount: float, details: str) -> Optional[int]:
        """Add withdrawal request."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "INSERT INTO withdrawals (user_id, amount, details) VALUES (?, ?, ?)",
                    (user_id, amount, details)
                )
                await db.commit()
                return cursor.lastrowid
        except Exception as e:
            print(f"Error adding withdrawal: {e}")
            return None

    async def get_pending_withdrawals(self) -> List[Tuple]:
        """Get all pending withdrawals."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT withdrawal_id, user_id, amount, details, requested_date
                FROM withdrawals WHERE status = 'pending'
                ORDER BY requested_date ASC
                """
            )
            return await cursor.fetchall()

    async def get_withdrawal(self, withdrawal_id: int) -> Optional[Tuple]:
        """Get withdrawal details."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT withdrawal_id, user_id, amount, details, status FROM withdrawals WHERE withdrawal_id = ?",
                (withdrawal_id,)
            )
            return await cursor.fetchone()

    async def complete_withdrawal(self, withdrawal_id: int) -> bool:
        """Mark withdrawal as paid."""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                cursor = await db.execute(
                    "SELECT user_id, amount FROM withdrawals WHERE withdrawal_id = ?",
                    (withdrawal_id,)
                )
                result = await cursor.fetchone()
                if not result:
                    return False
                
                user_id, amount = result
                
                await db.execute(
                    "UPDATE users SET balance = balance - ? WHERE user_id = ?",
                    (amount, user_id)
                )
                await db.execute(
                    "UPDATE withdrawals SET status = 'paid', processed_date = CURRENT_TIMESTAMP WHERE withdrawal_id = ?",
                    (withdrawal_id,)
                )
                await db.commit()
            return True
        except Exception as e:
            print(f"Error completing withdrawal: {e}")
            return False

    async def get_all_users(self) -> List[Tuple]:
        """Get all users."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT user_id, username, balance, joined_date, referral_count FROM users ORDER BY joined_date DESC"
            )
            return await cursor.fetchall()

    async def get_user_submissions(self, user_id: int) -> List[Tuple]:
        """Get user submission history."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                SELECT s.submission_id, t.description, t.price, s.status, s.submitted_date
                FROM submissions s
                JOIN tasks t ON s.task_id = t.task_id
                WHERE s.user_id = ?
                ORDER BY s.submitted_date DESC
                """,
                (user_id,)
            )
            return await cursor.fetchall()