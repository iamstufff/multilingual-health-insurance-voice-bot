"""Health-insurance policy catalog (static data).

Coverage amounts use universal numerals (e.g. "5 Lakh") so the same value reads
correctly across all five languages; only the surrounding sentence is localized.
"""

# Each policy: a stable key + the customer-facing numbers used in the recommendation.
POLICIES = {
    "essential": {
        "key": "essential",
        "cover": "₹5 Lakh",          # ₹5,00,000
        "premium": "₹450/month",
    },
    "family_floater": {
        "key": "family_floater",
        "cover": "₹10 Lakh",         # ₹10,00,000 shared
        "premium": "₹1,200/month",
    },
    "comprehensive": {
        "key": "comprehensive",
        "cover": "₹25 Lakh",         # ₹25,00,000
        "premium": "₹2,500/month",
    },
    "senior": {
        "key": "senior",
        "cover": "₹10 Lakh",         # ₹10,00,000
        "premium": "₹3,000/month",
    },
}

# Budget threshold (monthly premium, INR) above which a caller is treated as
# willing to pay for comprehensive cover.
HIGH_BUDGET_THRESHOLD = 2000
