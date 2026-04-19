from typing import Dict, Any
from datetime import datetime, timedelta


class MembershipPricingService:
    def __init__(self):
        # Base monthly prices for each tier
        self.base_monthly_prices = {
            "standard": 29.99,
            "premium": 49.99,
            "elite": 99.99
        }

        # Discount percentages for longer durations
        self.duration_discounts = {
            "monthly": 0,      # No discount
            "yearly": 20       # 20% discount for yearly
        }

    def calculate_price(self, tier: str, duration: str) -> Dict[str, Any]:
        """
        Calculate membership price based on tier and duration

        Args:
            tier: "standard", "premium", or "elite"
            duration: "monthly" or "yearly"
        """
        if tier not in self.base_monthly_prices:
            raise ValueError(f"Invalid tier: {tier}. Must be standard, premium, or elite")

        if duration not in self.duration_discounts:
            raise ValueError(f"Invalid duration: {duration}. Must be monthly or yearly")

        # Get base monthly price
        base_monthly = self.base_monthly_prices[tier]

        # Calculate based on duration
        if duration == "monthly":
            base_amount = base_monthly
            months = 1
        else:  # yearly
            base_amount = base_monthly * 12
            months = 12

        # Apply duration discount
        discount_percentage = self.duration_discounts[duration]
        discount_amount = (base_amount * discount_percentage) / 100
        final_amount = base_amount - discount_amount

        # Calculate valid until date
        valid_until = datetime.utcnow() + timedelta(days=30 * months)

        return {
            "tier": tier,
            "duration": duration,
            "months": months,
            "base_monthly_price": base_monthly,
            "base_amount": base_amount,
            "discount_percentage": discount_percentage,
            "discount_amount": discount_amount,
            "final_amount": round(final_amount, 2),
            "valid_until": valid_until,
            "breakdown": {
                "base_price": base_amount,
                "duration_discount": discount_amount,
                "total": round(final_amount, 2)
            },
            "features": self.get_tier_features(tier)
        }

    def get_tier_features(self, tier: str) -> Dict[str, Any]:
        """Get features included in each tier"""
        features = {
            "standard": {
                "gym_access": True,
                "basic_equipment": True,
                "locker_access": True,
                "group_classes": False,
                "personal_trainer": False,
                "nutrition_consultation": False,
                "premium_equipment": False,
                "guest_passes": 0,
                "description": "Basic gym access with standard equipment"
            },
            "premium": {
                "gym_access": True,
                "basic_equipment": True,
                "locker_access": True,
                "group_classes": True,
                "personal_trainer": "2 sessions/month",
                "nutrition_consultation": False,
                "premium_equipment": True,
                "guest_passes": 2,
                "description": "Enhanced access with group classes and trainer sessions"
            },
            "elite": {
                "gym_access": True,
                "basic_equipment": True,
                "locker_access": True,
                "group_classes": True,
                "personal_trainer": "Unlimited",
                "nutrition_consultation": True,
                "premium_equipment": True,
                "guest_passes": 5,
                "spa_access": True,
                "priority_booking": True,
                "description": "Premium experience with unlimited access and personalized services"
            }
        }
        return features.get(tier, {})

    def get_all_pricing_options(self) -> Dict[str, Any]:
        """Get all available pricing options"""
        options = {}

        for tier in self.base_monthly_prices.keys():
            options[tier] = {
                "monthly": self.calculate_price(tier, "monthly"),
                "yearly": self.calculate_price(tier, "yearly")
            }

        return options

    def compare_savings(self, tier: str) -> Dict[str, Any]:
        """Compare monthly vs yearly savings for a tier"""
        monthly_pricing = self.calculate_price(tier, "monthly")
        yearly_pricing = self.calculate_price(tier, "yearly")

        monthly_total_yearly = monthly_pricing["final_amount"] * 12
        yearly_total = yearly_pricing["final_amount"]

        savings = monthly_total_yearly - yearly_total
        savings_percentage = (savings / monthly_total_yearly) * 100

        return {
            "tier": tier,
            "monthly_option": {
                "price_per_month": monthly_pricing["final_amount"],
                "total_yearly_cost": monthly_total_yearly
            },
            "yearly_option": {
                "price_per_month": round(yearly_total / 12, 2),
                "total_yearly_cost": yearly_total
            },
            "savings": {
                "amount": round(savings, 2),
                "percentage": round(savings_percentage, 2)
            }
        }


# Create singleton instance
membership_pricing = MembershipPricingService()