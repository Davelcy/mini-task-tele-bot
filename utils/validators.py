from typing import Optional

class Validator:
    @staticmethod
    def validate_price(price_str: str) -> Optional[float]:
        """Validate price input."""
        try:
            price = float(price_str)
            return price if price > 0 else None
        except ValueError:
            return None

    @staticmethod
    def validate_description(description: str) -> bool:
        """Validate task description."""
        return 0 < len(description.strip()) <= 500

    @staticmethod
    def validate_withdrawal_amount(amount: float, balance: float) -> bool:
        """Validate withdrawal amount."""
        return 0 < amount <= balance

    @staticmethod
    def validate_withdrawal_details(details: str) -> bool:
        """Validate withdrawal details."""
        return 5 < len(details.strip()) <= 200