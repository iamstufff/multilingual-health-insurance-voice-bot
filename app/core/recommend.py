"""Deterministic, rule-based health-policy recommendation.

This is the compliant 'decision' core: given collected caller details it always
returns the same policy + the same coverage numbers, with no possibility of a
hallucinated benefit. The reasons that fired are returned so the explanation can
be rendered in any language (see core.i18n.render_recommendation).
"""

from .policies import POLICIES


def recommend(details: dict) -> dict:
    """Pick the best policy from caller `details`.

    details keys (all optional/defensive):
      age:int|None, family_size:int|None, conditions:list|None, budget:'high'|'low'|None
    """
    age = details.get("age")
    family = details.get("family_size") or 1
    conditions = details.get("conditions") or []
    budget = details.get("budget")

    # Ordered rules — first match wins. Order encodes priority.
    if age is not None and age >= 60:
        plan_key, reason_keys = "senior", ["senior"]
    elif conditions:
        plan_key, reason_keys = "comprehensive", ["conditions"]
    elif family > 1:
        plan_key, reason_keys = "family_floater", ["family"]
    elif budget == "high":
        plan_key, reason_keys = "comprehensive", ["budget"]
    else:
        plan_key, reason_keys = "essential", ["basic"]

    policy = POLICIES[plan_key]
    return {
        "plan_key": plan_key,
        "cover": policy["cover"],
        "premium": policy["premium"],
        "reason_keys": reason_keys,
    }
