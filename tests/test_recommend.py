from app.core import recommend
from app.core import i18n


def test_senior_first():
    rec = recommend.recommend({"age": 65, "family_size": 3, "conditions": ["diabetes"]})
    assert rec["plan_key"] == "senior"


def test_conditions_before_family():
    rec = recommend.recommend({"age": 40, "family_size": 3, "conditions": ["bp"]})
    assert rec["plan_key"] == "comprehensive"


def test_family_floater():
    rec = recommend.recommend({"age": 35, "family_size": 4, "conditions": []})
    assert rec["plan_key"] == "family_floater"


def test_high_budget_comprehensive():
    rec = recommend.recommend({"age": 30, "family_size": 1, "conditions": [], "budget": "high"})
    assert rec["plan_key"] == "comprehensive"


def test_essential_default():
    rec = recommend.recommend({"age": 26, "family_size": 1, "conditions": [], "budget": "low"})
    assert rec["plan_key"] == "essential"


def test_explanation_renders_in_all_languages():
    rec = recommend.recommend({"age": 35, "family_size": 4})
    for lang in i18n.SUPPORTED:
        text = i18n.render_recommendation(lang, rec)
        assert text and "{" not in text  # all placeholders filled
