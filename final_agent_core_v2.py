#!/usr/bin/env python3
"""
EGE Math Tutor AI Agent v2.0
Observe-Think-Act architecture with gamification, analytics, and adaptive learning.
"""

from __future__ import annotations

import random
from copy import deepcopy
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# Problem metadata helper
# ---------------------------------------------------------------------------

def _p(
    pid: str,
    question: str,
    answer: List[str],
    topic: str,
    ptype: str,
    difficulty: int,
    hint_1: str,
    hint_2: str,
    hint_3: str,
    explanation: str,
    estimated_time: int = 120,
    keywords: Optional[List[str]] = None,
    variation_of: Optional[str] = None,
) -> Dict[str, Any]:
    """Build a standardized problem record."""
    return {
        "id": pid,
        "question": question,
        "answer": answer,
        "topic": topic,
        "type": ptype,
        "difficulty": difficulty,
        "estimated_time": estimated_time,
        "hint_1": hint_1,
        "hint_2": hint_2,
        "hint_3": hint_3,
        "explanation": explanation,
        "keywords": keywords or [topic],
        "variation_of": variation_of,
    }


# ---------------------------------------------------------------------------
# Problem database — 50+ unique problems
# ---------------------------------------------------------------------------

_LEVEL_1: List[Dict[str, Any]] = [
    _p("alg_l1_01", "Solve: 2x + 5 = 13", ["4"], "linear_equations",
       "equation", 1, "Subtract 5 from both sides", "Then divide by 2",
       "2x = 8, so x = 4", "2x = 8, therefore x = 4", 90),
    _p("alg_l1_02", "Solve: 3x - 7 = 8", ["5"], "linear_equations",
       "equation", 1, "Add 7 to both sides", "Then divide by 3",
       "3x = 15, so x = 5", "3x = 15, therefore x = 5", 90),
    _p("alg_l1_03", "Solve: x² = 16", ["4", "-4"], "quadratic_equations",
       "equation", 1, "Take square root of both sides",
       "Remember ± symbol", "x = ±4", "√(x²) = √16 gives x = ±4", 100),
    _p("alg_l1_04", "Solve: 5x + 2 = 3x + 12", ["5"], "linear_equations",
       "equation", 1, "Move variable terms to one side",
       "Subtract 3x from both sides", "2x = 10, x = 5",
       "2x = 10, therefore x = 5", 120),
    _p("alg_l1_05", "Solve: x/2 + 3 = 7", ["8"], "linear_equations",
       "equation", 1, "Subtract 3 from both sides",
       "Multiply both sides by 2", "x/2 = 4, so x = 8",
       "x/2 = 4, therefore x = 8", 100),
    _p("alg_l1_06", "Solve: 0.5x - 1 = 4", ["10"], "linear_equations",
       "equation", 1, "Add 1 to both sides",
       "Divide by 0.5 (or multiply by 2)", "0.5x = 5, x = 10",
       "0.5x = 5, therefore x = 10", 100),
    _p("alg_l1_07", "Solve: 2(x + 3) = 14", ["4"], "linear_equations",
       "equation", 1, "Divide both sides by 2",
       "Then subtract 3", "x + 3 = 7, so x = 4",
       "Expand or divide: x + 3 = 7, x = 4", 110),
    _p("alg_l1_08", "Solve: x² - 9 = 0", ["3", "-3"],
       "quadratic_equations", "equation", 1,
       "Add 9 to both sides", "Take square root",
       "x² = 9, x = ±3", "x² = 9, therefore x = ±3", 100),
    _p("alg_l1_09", "Solve: x² + 5x + 6 = 0", ["-2", "-3"],
       "quadratic_equations", "equation", 1,
       "Try factoring", "(x+2)(x+3) = 0",
       "x = -2 or x = -3", "Factors: (x+2)(x+3) = 0", 130),
    _p("alg_l1_10", "Solve: 4x - 1 = 2x + 9", ["5"], "linear_equations",
       "equation", 1, "Collect x terms on one side",
       "Subtract 2x", "2x = 10, x = 5", "2x = 10, x = 5", 100),
    _p("alg_l1_11", "Solve: 3(x - 1) = 12", ["5"], "linear_equations",
       "equation", 1, "Divide by 3", "Add 1 to both sides",
       "x - 1 = 4, x = 5", "x - 1 = 4, therefore x = 5", 100),
    _p("alg_l1_12", "Solve: -2x + 6 = 2", ["2"], "linear_equations",
       "equation", 1, "Subtract 6", "Divide by -2",
       "-2x = -4, x = 2", "-2x = -4, x = 2", 100),
    _p("log_l1_01", "Solve: log₂(x) = 3", ["8"], "logarithm_basics",
       "equation", 1, "log₂(x) = 3 means 2³ = x",
       "Calculate 2³", "x = 8", "x = 2³ = 8", 100),
    _p("log_l1_02", "Calculate: log₃(27)", ["3"], "logarithm_basics",
       "equation", 1, "Find: 3? = 27", "3³ = 27",
       "log₃(27) = 3", "Because 3³ = 27", 90),
    _p("log_l1_03", "Calculate: log₁₀(100)", ["2"], "logarithm_basics",
       "equation", 1, "What power of 10 gives 100?",
       "10² = 100", "log₁₀(100) = 2", "10² = 100", 80),
    _p("word_l1_01",
       "A number increased by 7 equals 15. Find the number.",
       ["8"], "word_problems", "equation", 1,
       "Let x be the number", "Equation: x + 7 = 15",
       "x = 8", "x + 7 = 15, so x = 8", 120),
]

_LEVEL_2: List[Dict[str, Any]] = [
    _p("alg_l2_01", "Solve: (x-2)(x+3) = 0", ["2", "-3"],
       "quadratic_equations", "equation", 2,
       "Product equals zero when a factor is zero",
       "x - 2 = 0 or x + 3 = 0", "x = 2 or x = -3",
       "Zero product property", 120),
    _p("alg_l2_02", "Solve: x² - 5x + 6 = 0", ["2", "3"],
       "quadratic_equations", "equation", 2,
       "Factor the quadratic", "(x-2)(x-3) = 0",
       "x = 2 or x = 3", "(x-2)(x-3) = 0", 130),
    _p("alg_l2_03", "Solve: 2x² - 8 = 0", ["2", "-2"],
       "quadratic_equations", "equation", 2,
       "Add 8, divide by 2", "x² = 4", "x = ±2",
       "x² = 4, x = ±2", 110),
    _p("alg_l2_04", "Solve: |x - 1| = 4", ["5", "-3"],
       "absolute_value", "equation", 2,
       "Two cases: x-1=4 or x-1=-4",
       "x = 5 or x = -3", "Both solutions valid",
       "Absolute value splits into two equations", 140),
    _p("alg_l2_05", "Solve: 3/(x-1) = 2", ["2.5"], "rational_equations",
       "equation", 2, "Cross multiply or multiply by (x-1)",
       "3 = 2(x-1)", "x = 2.5", "3 = 2x - 2, x = 2.5", 150),
    _p("log_l2_01",
       "Solve: 2log₉²(x) - 3log₉(x) + 1 = 0", ["3", "9"],
       "logarithm_substitution", "equation", 2,
       "Let t = log₉(x)", "Solve 2t² - 3t + 1 = 0",
       "t = 0.5 or 1 → x = 3 or 9", "Substitution method", 180),
    _p("log_l2_02", "Solve: log₃(x) + log₃(x-2) = 1", ["3"],
       "logarithm_equations", "equation", 2,
       "log(a)+log(b)=log(ab)", "x(x-2)=3",
       "x=3 (reject x=-1)", "Domain: x > 2", 170),
    _p("log_l2_03", "Solve: log₂(x+1) = 4", ["15"], "logarithm_basics",
       "equation", 2, "Convert: x+1 = 2⁴",
       "2⁴ = 16", "x = 15", "x + 1 = 16", 100),
    _p("alg_l2_06", "Solve: x² + 2x - 15 = 0", ["3", "-5"],
       "quadratic_equations", "equation", 2,
       "Factor or use formula", "(x+5)(x-3)=0",
       "x = -5 or x = 3", "Factored form", 140),
    _p("alg_l2_07", "Solve: 5x - 3 > 12", ["3"], "inequalities",
       "inequality", 2, "Add 3 to both sides",
       "Divide by 5", "x > 3", "x > 3 (strict inequality)", 100),
    _p("alg_l2_08", "Evaluate: 2³ · 2⁻¹", ["4"], "exponents",
       "evaluation", 2, "Add exponents when multiplying",
       "2^(3-1) = 2²", "Answer: 4", "2² = 4", 80),
    _p("word_l2_01",
       "The sum of two consecutive integers is 25. Find them.",
       ["12", "13"], "word_problems", "equation", 2,
       "Let x and x+1", "x + (x+1) = 25",
       "x = 12, next is 13", "12 + 13 = 25", 150),
    _p("alg_l2_09", "Solve: √(x+5) = 4", ["11"], "radicals",
       "equation", 2, "Square both sides",
       "x + 5 = 16", "x = 11", "Check: √(16)=4", 130),
]

_LEVEL_3: List[Dict[str, Any]] = [
    _p("alg_l3_01", "Solve: 4(x-3) + 2x = 18", ["5"],
       "linear_equations", "equation", 3,
       "Expand: 4x - 12 + 2x = 18", "6x = 30",
       "x = 5", "6x = 30", 120),
    _p("alg_l3_02", "Solve: x² - 4x + 4 = 0", ["2"],
       "quadratic_equations", "equation", 3,
       "Perfect square?", "(x-2)² = 0",
       "x = 2 (double root)", "(x-2)² = 0", 110),
    _p("log_l3_01",
       "Solve: log₂(2x²-13x+20) - 1/log₃(x+7) ≤ 0",
       ["(-7,-6)", "[2,2.5]"], "logarithm_inequalities",
       "inequality", 3, "Find domain restrictions",
       "Find zeros of numerator/denominator",
       "Sign analysis on intervals", "Method of intervals", 300),
    _p("log_l3_02",
       "Solve: log₄(64x) - 2/(log₂⁴(x)-log₄(x³)) > -1",
       ["(0,1)", "(4,64)"], "complex_logarithm",
       "inequality", 3, "Let t = log₄(x)",
       "Simplify denominator", "Interval method",
       "Substitution t = log₄(x)", 320),
    _p("alg_l3_03", "Solve: 2^(x+1) = 16", ["3"], "exponents",
       "equation", 3, "Write 16 as power of 2",
       "2⁴ = 16", "x + 1 = 4, x = 3", "x + 1 = 4", 100),
    _p("alg_l3_04", "Solve: (x-1)/(x+2) ≥ 0", ["(-∞,-2)", "[1,∞)"],
       "rational_equations", "inequality", 3,
       "Find critical points x=-2, x=1",
       "Test intervals", "Sign chart",
       "Exclude x = -2", 180),
    _p("alg_l3_05", "Solve: log₅(x) = 2", ["25"], "logarithm_basics",
       "equation", 3, "x = 5²", "25",
       "x = 25", "x = 5²", 90),
    _p("alg_l3_06", "Solve: x² + 6x + 9 = 0", ["-3"],
       "quadratic_equations", "equation", 3,
       "Factor", "(x+3)²=0", "x = -3",
       "Repeated root", 100),
    _p("alg_l3_07", "Solve: 3ˣ = 81", ["4"], "exponents",
       "equation", 3, "81 = 3⁴", "x = 4",
       "x = 4", "3⁴ = 81", 90),
    _p("alg_l3_08", "Solve: log₂(x-1) + log₂(x+3) = 3", ["3"],
       "logarithm_equations", "equation", 3,
       "Combine logs", "(x-1)(x+3)=8",
       "x²+2x-7=8 → check domain", "x=3 valid", 200),
    _p("alg_l3_09", "Solve: |2x - 5| ≤ 3", ["1", "4"],
       "absolute_value", "inequality", 3,
       "-3 ≤ 2x-5 ≤ 3", "Add 5, divide by 2",
       "1 ≤ x ≤ 4", "Compound inequality", 150),
]

_LEVEL_4: List[Dict[str, Any]] = [
    _p("alg_l4_01", "Solve: |x - 3| = 5", ["8", "-2"],
       "absolute_value", "equation", 4,
       "x-3=5 or x-3=-5", "x=8 or x=-2",
       "Both valid", "Two-case method", 120),
    _p("alg_l4_02", "Solve: x/(x-1) + (x+1)/(x+2) = 2", ["1"],
       "rational_equations", "equation", 4,
       "Common denominator", "Simplify",
       "x=1 (check domain)", "Domain restrictions apply", 200),
    _p("log_l4_01",
       "Solve: 45/(log₂²(x)+6log₂(x)) + 14/(...) > 0",
       ["(1/64,1/32)", "(1/8,1/2)"], "advanced_logarithm",
       "inequality", 4, "Let u = log₂²(x)+6log₂(x)",
       "Analyze sign of rational expression",
       "Interval analysis", "Substitution u", 350),
    _p("alg_l4_03", "Solve: √(2x+3) = x", ["3"],
       "radicals", "equation", 4, "Square both sides",
       "Check extraneous solutions", "x=3 works",
       "Always verify after squaring", 180),
    _p("alg_l4_04", "Solve: 2ˣ⁺¹ - 2ˣ = 8", ["3"], "exponents",
       "equation", 4, "Factor 2ˣ", "2ˣ(2-1)=8",
       "2ˣ=8, x=3", "2ˣ = 8", 140),
    _p("log_l4_02", "Solve: log₂(x) · log_x(2) = 1", ["2"],
       "logarithm_equations", "equation", 4,
       "Change of base", "log_x(2)=1/log₂(x)",
       "Let t=log₂(x)", "t·(1/t)=1 identity", 200),
    _p("alg_l4_05", "Solve: (x²-1)/(x-1) = 5", ["5"],
       "rational_equations", "equation", 4,
       "Factor numerator", "x+1=5 for x≠1",
       "x=4", "Cancel (x-1) when x≠1", 150),
    _p("alg_l4_06", "Solve: 3|x-2| - 4 = 5", ["5", "-1"],
       "absolute_value", "equation", 4,
       "|x-2|=3", "x-2=±3",
       "x=5 or x=-1", "|x-2|=3", 140),
]

_LEVEL_5: List[Dict[str, Any]] = [
    _p("alg_l5_01",
       "Solve: (x²-3x+2)/(x-1) + (x²+x-6)/(x+2) = 2x",
       ["0"], "rational_equations", "equation", 5,
       "Factor numerators first", "Cancel common factors",
       "x=0 after domain check", "Expert combined rational equation", 280),
    _p("log_l5_01",
       "Solve: x² · log₆₂₅(6-x) ≤ log₅((x-6)²)",
       ["[-2-√2,2√2]", "[5,6)"], "advanced_logarithm",
       "inequality", 5, "Use (6-x)² symmetry",
       "Substitute t=log₅(6-x)",
       "Case analysis on t", "EGE-level logarithm", 400),
    _p("alg_l5_02", "Solve: 2ˣ + 2⁻ˣ = 5/2", ["1"], "exponents",
       "equation", 5, "Let t=2ˣ", "t+1/t=5/2",
       "Quadratic in t", "t=2, x=1", 200),
    _p("log_l5_02",
       "Solve: log₃(x²-4) - log₃(x+2) = 1", ["5"],
       "logarithm_equations", "equation", 5,
       "Quotient rule", "x²-4=(x+2)(x-2)",
       "x-2=3", "x=5, check domain", 220),
    _p("alg_l5_03", "Solve: |x² - 4| = 3", ["√7", "-√7", "1", "-1"],
       "absolute_value", "equation", 5,
       "x²-4=3 or x²-4=-3", "Solve each quadratic",
       "Four solutions possible", "Split absolute value", 250),
]

PROBLEMS_BY_LEVEL: Dict[int, List[Dict[str, Any]]] = {
    1: _LEVEL_1,
    2: _LEVEL_2,
    3: _LEVEL_3,
    4: _LEVEL_4,
    5: _LEVEL_5,
}

ALL_TOPICS = sorted({
    p["topic"] for level in PROBLEMS_BY_LEVEL.values() for p in level
})


class ProblemDatabase:
    """Indexed access to 50+ unique EGE problems."""

    def __init__(self) -> None:
        self._by_id: Dict[str, Dict[str, Any]] = {}
        self._by_level: Dict[int, List[Dict[str, Any]]] = {}
        self._build_index()

    def _build_index(self) -> None:
        for level, problems in PROBLEMS_BY_LEVEL.items():
            self._by_level[level] = problems
            for prob in problems:
                if prob["id"] in self._by_id:
                    raise ValueError(f"Duplicate problem id: {prob['id']}")
                self._by_id[prob["id"]] = prob

    def get_by_id(self, problem_id: str) -> Optional[Dict[str, Any]]:
        return self._by_id.get(problem_id)

    def get_level(self, level: int) -> List[Dict[str, Any]]:
        return list(self._by_level.get(level, []))

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self._by_id.values())

    def count(self) -> int:
        return len(self._by_id)

    def filter(
        self,
        level: Optional[int] = None,
        topic: Optional[str] = None,
        exclude_ids: Optional[Set[str]] = None,
    ) -> List[Dict[str, Any]]:
        result = self.get_all()
        if level is not None:
            result = [p for p in result if p["difficulty"] == level]
        if topic:
            result = [p for p in result if p["topic"] == topic]
        if exclude_ids:
            result = [p for p in result if p["id"] not in exclude_ids]
        return result


PROBLEM_DB = ProblemDatabase()

# Legacy shape for backward compatibility
PROBLEMS_DATABASE: Dict[int, Dict[str, List[Dict[str, Any]]]] = {}
for lvl, probs in PROBLEMS_BY_LEVEL.items():
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for prob in probs:
        key = prob["topic"].split("_")[0]
        grouped.setdefault(key, []).append(prob)
    PROBLEMS_DATABASE[lvl] = grouped


# ---------------------------------------------------------------------------
# Achievements — 24 badges
# ---------------------------------------------------------------------------

BADGE_DEFINITIONS: List[Dict[str, Any]] = [
    {"id": "first_step", "name": "First Step", "category": "milestone",
     "rarity": "common", "icon": "🎯",
     "description": "Solve your first problem"},
    {"id": "novice_10", "name": "Novice", "category": "milestone",
     "rarity": "common", "icon": "📘",
     "description": "Solve 10 problems"},
    {"id": "scholar_50", "name": "Scholar", "category": "milestone",
     "rarity": "rare", "icon": "📚",
     "description": "Solve 50 problems"},
    {"id": "expert_100", "name": "Expert", "category": "milestone",
     "rarity": "epic", "icon": "🎓",
     "description": "Solve 100 problems"},
    {"id": "master_level5", "name": "Master", "category": "milestone",
     "rarity": "legendary", "icon": "👑",
     "description": "Reach Level 5"},
    {"id": "streak_5", "name": "On Fire", "category": "streak",
     "rarity": "common", "icon": "🔥",
     "description": "5 correct in a row"},
    {"id": "streak_10", "name": "Unstoppable", "category": "streak",
     "rarity": "rare", "icon": "⚡",
     "description": "10 correct in a row"},
    {"id": "streak_20", "name": "Legendary Streak", "category": "streak",
     "rarity": "legendary", "icon": "🌟",
     "description": "20 correct in a row"},
    {"id": "speed_fast", "name": "Quick Solver", "category": "speed",
     "rarity": "common", "icon": "⏱️",
     "description": "Solve under 60 seconds"},
    {"id": "speed_runner", "name": "Speed Runner", "category": "speed",
     "rarity": "rare", "icon": "🏃",
     "description": "5 fast solves"},
    {"id": "perfect_5", "name": "Flawless Five", "category": "perfect",
     "rarity": "rare", "icon": "💎",
     "description": "5 correct without hints"},
    {"id": "perfect_run", "name": "Perfect Run", "category": "perfect",
     "rarity": "epic", "icon": "✨",
     "description": "10 correct without hints"},
    {"id": "hint_free", "name": "Independent", "category": "perfect",
     "rarity": "common", "icon": "🧠",
     "description": "Solve 20 without hints"},
    {"id": "linear_master", "name": "Linear Master", "category": "mastery",
     "rarity": "rare", "icon": "📐",
     "description": "100% linear equations mastery"},
    {"id": "quad_master", "name": "Quadratic Master", "category": "mastery",
     "rarity": "rare", "icon": "📊",
     "description": "100% quadratic mastery"},
    {"id": "log_master", "name": "Logarithm Master", "category": "mastery",
     "rarity": "epic", "icon": "📈",
     "description": "100% logarithm mastery"},
    {"id": "review_10", "name": "Reviewer", "category": "learning",
     "rarity": "common", "icon": "🔄",
     "description": "Complete 10 spaced reviews"},
    {"id": "weekly_complete", "name": "Challenge Champion",
     "category": "challenge", "rarity": "epic", "icon": "🏆",
     "description": "Complete a weekly challenge"},
    {"id": "accuracy_80", "name": "Sharp Mind", "category": "perfect",
     "rarity": "rare", "icon": "🎯",
     "description": "80%+ accuracy (20+ attempts)"},
    {"id": "accuracy_95", "name": "Precision", "category": "perfect",
     "rarity": "legendary", "icon": "🏅",
     "description": "95%+ accuracy (30+ attempts)"},
    {"id": "night_owl", "name": "Night Owl", "category": "fun",
     "rarity": "common", "icon": "🦉",
     "description": "Study after 10 PM"},
    {"id": "early_bird", "name": "Early Bird", "category": "fun",
     "rarity": "common", "icon": "🌅",
     "description": "Study before 7 AM"},
    {"id": "xp_500", "name": "XP Hunter", "category": "milestone",
     "rarity": "rare", "icon": "⭐",
     "description": "Earn 500 XP"},
    {"id": "xp_2000", "name": "XP Legend", "category": "milestone",
     "rarity": "legendary", "icon": "💫",
     "description": "Earn 2000 XP"},
]


class AchievementSystem:
    """Evaluates and unlocks badges."""

    def __init__(self) -> None:
        self.definitions = {b["id"]: b for b in BADGE_DEFINITIONS}

    def check_unlocks(
        self, profile: "StudentProfile", context: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        ctx = context or {}
        newly: List[Dict[str, Any]] = []
        checks = self._build_checks(profile, ctx)
        for badge_id, condition in checks.items():
            if badge_id in profile.unlocked_badges:
                continue
            if condition():
                profile.unlocked_badges.add(badge_id)
                badge = deepcopy(self.definitions[badge_id])
                badge["unlocked_at"] = datetime.now().isoformat()
                newly.append(badge)
        return newly

    def _build_checks(
        self, p: "StudentProfile", ctx: Dict
    ) -> Dict[str, Any]:
        fast_count = sum(
            1 for h in p.detailed_history
            if h.get("correct") and h.get("time_spent", 999) < 60
        )
        no_hint_streak = ctx.get("no_hint_streak", 0)
        hour = datetime.now().hour

        def mastery(topic: str) -> float:
            return p.mastery.get(topic, 0.0)

        return {
            "first_step": lambda: p.total_problems >= 1,
            "novice_10": lambda: p.total_problems >= 10,
            "scholar_50": lambda: p.total_problems >= 50,
            "expert_100": lambda: p.total_problems >= 100,
            "master_level5": lambda: p.difficulty_level >= 5,
            "streak_5": lambda: p.best_streak >= 5,
            "streak_10": lambda: p.best_streak >= 10,
            "streak_20": lambda: p.best_streak >= 20,
            "speed_fast": lambda: ctx.get("time_spent", 999) < 60
            and ctx.get("correct"),
            "speed_runner": lambda: fast_count >= 5,
            "perfect_5": lambda: no_hint_streak >= 5,
            "perfect_run": lambda: no_hint_streak >= 10,
            "hint_free": lambda: p.total_problems - p.hint_requests >= 20,
            "linear_master": lambda: mastery("linear_equations") >= 100,
            "quad_master": lambda: mastery("quadratic_equations") >= 100,
            "log_master": lambda: (
                mastery("logarithm_basics") >= 100
                or mastery("logarithm_equations") >= 100
            ),
            "review_10": lambda: p.spaced_reviews_completed >= 10,
            "weekly_complete": lambda: p.weekly_challenges_completed >= 1,
            "accuracy_80": lambda: p.total_problems >= 20
            and p.get_stats()["accuracy"] >= 80,
            "accuracy_95": lambda: p.total_problems >= 30
            and p.get_stats()["accuracy"] >= 95,
            "night_owl": lambda: hour >= 22,
            "early_bird": lambda: hour < 7,
            "xp_500": lambda: p.xp >= 500,
            "xp_2000": lambda: p.xp >= 2000,
        }

    def get_all_badges(self, unlocked: Set[str]) -> List[Dict[str, Any]]:
        result = []
        for badge in BADGE_DEFINITIONS:
            item = deepcopy(badge)
            item["unlocked"] = badge["id"] in unlocked
            result.append(item)
        return result


# ---------------------------------------------------------------------------
# Spaced repetition
# ---------------------------------------------------------------------------

SR_INTERVALS = [1, 3, 7, 14, 30]  # days


class SpacedRepetitionEngine:
    """SM-2 inspired intervals for problem review."""

    def __init__(self) -> None:
        self.cards: Dict[str, Dict[str, Any]] = {}

    def record_attempt(
        self, problem_id: str, correct: bool, student_key: str
    ) -> None:
        key = f"{student_key}:{problem_id}"
        card = self.cards.get(key, {
            "problem_id": problem_id,
            "repetitions": 0,
            "interval_index": 0,
            "next_review": datetime.now().isoformat(),
        })
        if correct:
            card["repetitions"] += 1
            idx = min(card["interval_index"] + 1, len(SR_INTERVALS) - 1)
            card["interval_index"] = idx
            days = SR_INTERVALS[idx]
        else:
            card["repetitions"] = 0
            card["interval_index"] = 0
            days = SR_INTERVALS[0]
        card["next_review"] = (
            datetime.now() + timedelta(days=days)
        ).isoformat()
        self.cards[key] = card

    def get_due(self, student_key: str) -> List[str]:
        now = datetime.now()
        due = []
        prefix = f"{student_key}:"
        for key, card in self.cards.items():
            if not key.startswith(prefix):
                continue
            next_dt = datetime.fromisoformat(card["next_review"])
            if next_dt <= now:
                due.append(card["problem_id"])
        return due

    def get_card_state(
        self, student_key: str
    ) -> List[Dict[str, Any]]:
        prefix = f"{student_key}:"
        return [
            v for k, v in self.cards.items() if k.startswith(prefix)
        ]


# ---------------------------------------------------------------------------
# Analytics
# ---------------------------------------------------------------------------

class AnalyticsCalculator:
    """Aggregates learning metrics for dashboards."""

    @staticmethod
    def compute(profile: "StudentProfile") -> Dict[str, Any]:
        history = profile.detailed_history
        total = profile.total_problems
        accuracy = profile.get_stats()["accuracy"]

        # Last 30 days accuracy trend
        trend: List[Dict[str, Any]] = []
        for day_offset in range(29, -1, -1):
            day = (datetime.now() - timedelta(days=day_offset)).date()
            day_entries = [
                h for h in history
                if h.get("timestamp", "")[:10] == day.isoformat()
            ]
            if day_entries:
                correct = sum(1 for e in day_entries if e.get("correct"))
                trend.append({
                    "date": day.isoformat(),
                    "accuracy": round(correct / len(day_entries) * 100, 1),
                    "count": len(day_entries),
                })
            else:
                trend.append({
                    "date": day.isoformat(),
                    "accuracy": 0,
                    "count": 0,
                })

        topic_stats: Dict[str, Dict[str, Any]] = {}
        for entry in history:
            topic = entry.get("topic", "unknown")
            if topic not in topic_stats:
                topic_stats[topic] = {
                    "attempts": 0, "correct": 0, "time_total": 0
                }
            topic_stats[topic]["attempts"] += 1
            if entry.get("correct"):
                topic_stats[topic]["correct"] += 1
            topic_stats[topic]["time_total"] += entry.get("time_spent", 0)

        topic_performance = []
        for topic, data in topic_stats.items():
            acc = (
                data["correct"] / data["attempts"] * 100
                if data["attempts"] else 0
            )
            topic_performance.append({
                "topic": topic,
                "accuracy": round(acc, 1),
                "attempts": data["attempts"],
                "avg_time": round(
                    data["time_total"] / max(data["attempts"], 1), 1
                ),
            })

        time_by_topic = [
            {"topic": t["topic"], "seconds": topic_stats[t["topic"]]["time_total"]}
            for t in topic_performance
        ]

        avg_time = (
            sum(h.get("time_spent", 0) for h in history) / len(history)
            if history else 0
        )

        return {
            "total_problems": total,
            "accuracy": accuracy,
            "current_streak": profile.consecutive_correct,
            "best_streak": profile.best_streak,
            "total_study_seconds": profile.total_study_seconds,
            "avg_time_per_problem": round(avg_time, 1),
            "accuracy_trend": trend,
            "topic_performance": topic_performance,
            "time_by_topic": time_by_topic,
            "mastery": profile.mastery,
            "problems_per_day": AnalyticsCalculator._problems_per_day(
                history
            ),
            "estimated_mastery": round(
                sum(profile.mastery.values()) / max(len(profile.mastery), 1),
                1,
            ),
        }

    @staticmethod
    def _problems_per_day(history: List[Dict]) -> float:
        if not history:
            return 0.0
        dates = {h.get("timestamp", "")[:10] for h in history}
        if not dates:
            return 0.0
        span = max(
            (
                datetime.now().date()
                - datetime.fromisoformat(min(dates)).date()
            ).days,
            1,
        )
        return round(len(history) / span, 2)


# ---------------------------------------------------------------------------
# Weekly challenges
# ---------------------------------------------------------------------------

def get_week_key(dt: Optional[datetime] = None) -> str:
    dt = dt or datetime.now()
    year, week, _ = dt.isocalendar()
    return f"{year}-W{week:02d}"


class WeeklyChallengeManager:
    """Rotating weekly problem sets."""

    def __init__(self, db: ProblemDatabase) -> None:
        self.db = db

    def get_challenge_problems(self, count: int = 4) -> List[Dict[str, Any]]:
        hard = self.db.filter(level=4) + self.db.filter(level=5)
        random.seed(get_week_key())
        if len(hard) < count:
            hard = self.db.get_all()
        return random.sample(hard, min(count, len(hard)))

    def time_remaining_seconds(self) -> int:
        now = datetime.now()
        days_until_monday = (7 - now.weekday()) % 7
        if days_until_monday == 0:
            days_until_monday = 7
        end = (now + timedelta(days=days_until_monday)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        return max(int((end - now).total_seconds()), 0)


# ---------------------------------------------------------------------------
# Student profile (enhanced, backward compatible)
# ---------------------------------------------------------------------------

class StudentProfile:
    """Tracks learning state, history, mastery, and settings."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.created_at = datetime.now()
        self.history: List[Dict[str, Any]] = []
        self.detailed_history: List[Dict[str, Any]] = []
        self.solved_problem_ids: Set[str] = set()
        self.weak_areas: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        self.mastery: Dict[str, float] = {t: 0.0 for t in ALL_TOPICS}
        self.topic_attempts: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        self.topic_correct: Dict[str, int] = {t: 0 for t in ALL_TOPICS}
        self.difficulty_level = 1
        self.consecutive_correct = 0
        self.consecutive_wrong = 0
        self.best_streak = 0
        self.xp = 0
        self.total_problems = 0
        self.correct_problems = 0
        self.hint_requests = 0
        self.total_study_seconds = 0
        self.unlocked_badges: Set[str] = set()
        self.spaced_reviews_completed = 0
        self.weekly_challenges_completed = 0
        self.weekly_progress: Dict[str, List[str]] = {}
        self.settings: Dict[str, Any] = {
            "theme": "dark",
            "difficulty_curve": "normal",
            "max_hints": 3,
            "timer_enabled": True,
            "sound_enabled": False,
            "ui_scale": 100,
            "language": "en",
        }
        self._no_hint_streak = 0

    def add_attempt(
        self,
        topic: str,
        correct: bool,
        problem_id: str,
        time_spent: int = 0,
        hints_used: int = 0,
        question: str = "",
    ) -> None:
        self.total_problems += 1
        self.total_study_seconds += time_spent
        self.solved_problem_ids.add(problem_id)
        entry = {
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "correct": correct,
            "problem_id": problem_id,
            "difficulty": self.difficulty_level,
            "time_spent": time_spent,
            "hints_used": hints_used,
            "question": question,
        }
        self.history.append(entry)
        self.detailed_history.append(entry)

        self.topic_attempts[topic] = self.topic_attempts.get(topic, 0) + 1
        if correct:
            self.consecutive_correct += 1
            self.consecutive_wrong = 0
            self.correct_problems += 1
            self.topic_correct[topic] = self.topic_correct.get(topic, 0) + 1
            bonus = 10 if time_spent < 60 else 0
            self.xp += self.difficulty_level * 15 + bonus
            if hints_used == 0:
                self._no_hint_streak += 1
            else:
                self._no_hint_streak = 0
        else:
            self.consecutive_wrong += 1
            self.consecutive_correct = 0
            self._no_hint_streak = 0
            self.weak_areas[topic] = self.weak_areas.get(topic, 0) + 1

        if self.consecutive_correct > self.best_streak:
            self.best_streak = self.consecutive_correct

        self._update_mastery(topic)

    def _update_mastery(self, topic: str) -> None:
        attempts = self.topic_attempts.get(topic, 0)
        correct = self.topic_correct.get(topic, 0)
        if attempts == 0:
            return
        accuracy = correct / attempts
        volume_factor = min(attempts / 10, 1.0)
        self.mastery[topic] = round(accuracy * volume_factor * 100, 1)

    def adjust_difficulty(self) -> bool:
        curve = self.settings.get("difficulty_curve", "normal")
        if curve == "fast":
            up_threshold, down_threshold = 2, 1
        elif curve == "slow":
            up_threshold, down_threshold = 5, 3
        else:
            up_threshold, down_threshold = 3, 2
        leveled_up = False
        if (
            self.consecutive_correct >= up_threshold
            and self.difficulty_level < 5
        ):
            self.difficulty_level += 1
            self.consecutive_correct = 0
            leveled_up = True
        elif (
            self.consecutive_wrong >= down_threshold
            and self.difficulty_level > 1
        ):
            self.difficulty_level -= 1
            self.consecutive_wrong = 0
        return leveled_up

    def get_weakest_topic(self) -> str:
        if not self.mastery:
            return ALL_TOPICS[0]
        return min(self.mastery, key=self.mastery.get)

    def get_stats(self) -> Dict[str, Any]:
        accuracy = (
            self.correct_problems / self.total_problems * 100
            if self.total_problems > 0 else 0
        )
        return {
            "name": self.name,
            "level": self.difficulty_level,
            "xp": self.xp,
            "total_problems": self.total_problems,
            "correct_problems": self.correct_problems,
            "accuracy": round(accuracy, 1),
            "streak": self.consecutive_correct,
            "best_streak": self.best_streak,
            "weak_areas": self.weak_areas,
            "hint_requests": self.hint_requests,
            "total_study_seconds": self.total_study_seconds,
            "badges_unlocked": len(self.unlocked_badges),
            "mastery": self.mastery,
        }

    def get_history(
        self,
        topic: Optional[str] = None,
        correct_only: Optional[bool] = None,
        sort_by: str = "date",
    ) -> List[Dict[str, Any]]:
        items = list(self.detailed_history)
        if topic:
            items = [i for i in items if i.get("topic") == topic]
        if correct_only is not None:
            items = [i for i in items if i.get("correct") == correct_only]
        if sort_by == "difficulty":
            items.sort(key=lambda x: x.get("difficulty", 0), reverse=True)
        elif sort_by == "time":
            items.sort(key=lambda x: x.get("time_spent", 0))
        else:
            items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return items

    def no_hint_streak(self) -> int:
        return self._no_hint_streak


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

class RecommendationEngine:
    """Suggests problems based on mastery and history."""

    def __init__(self, db: ProblemDatabase) -> None:
        self.db = db

    def recommend(
        self,
        profile: StudentProfile,
        count: int = 3,
        sr_due: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        recommendations: List[Dict[str, Any]] = []
        sr_due = sr_due or []

        for pid in sr_due[:2]:
            prob = self.db.get_by_id(pid)
            if prob:
                recommendations.append({
                    **prob,
                    "reason": "Due for spaced repetition review",
                })

        weakest = profile.get_weakest_topic()
        candidates = self.db.filter(
            level=profile.difficulty_level,
            topic=weakest,
            exclude_ids=profile.solved_problem_ids,
        )
        if not candidates:
            candidates = self.db.filter(level=profile.difficulty_level)

        remaining = count - len(recommendations)
        if candidates and remaining > 0:
            picks = random.sample(
                candidates, min(remaining, len(candidates))
            )
            for p in picks:
                recommendations.append({
                    **p,
                    "reason": f"Practice {weakest.replace('_', ' ')}",
                })

        return recommendations[:count]


# ---------------------------------------------------------------------------
# AI Agent (Observe-Think-Act preserved)
# ---------------------------------------------------------------------------

class EGEMathTutorAgent:
    """EGE tutor with v2 features; core O-T-A loop unchanged."""

    def __init__(self) -> None:
        self.current_problem: Optional[Dict[str, Any]] = None
        self.hint_level = 0
        self.problem_started_at: Optional[datetime] = None
        self.db = PROBLEM_DB
        self.achievements = AchievementSystem()
        self.spaced_rep = SpacedRepetitionEngine()
        self.analytics = AnalyticsCalculator()
        self.recommendations = RecommendationEngine(self.db)
        self.weekly = WeeklyChallengeManager(self.db)

    def observe(
        self, student: StudentProfile, user_input: Optional[str] = None
    ) -> Dict[str, Any]:
        return {
            "student_name": student.name,
            "student_answer": user_input,
            "total_problems_solved": student.total_problems,
            "current_difficulty": student.difficulty_level,
            "current_streak": student.consecutive_correct,
            "accuracy_rate": student.get_stats()["accuracy"],
            "weakest_topic": student.get_weakest_topic(),
            "weak_areas": student.weak_areas,
            "xp_total": student.xp,
            "current_problem": self.current_problem,
            "mastery": student.mastery,
        }

    def think(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        if not observation["current_problem"]:
            return {"action": "generate_problem", "reason": "No problem loaded"}

        user_answer = observation["student_answer"]
        if user_answer is None:
            return {
                "correct": None,
                "action": "provide_hint",
                "reason": "Student requested hint",
                "should_adjust_difficulty": False,
            }

        problem = observation["current_problem"]
        correct = self._check_answer_correctness(
            user_answer, problem["answer"]
        )
        if correct:
            action, reason = "generate_problem", "Correct — next problem"
        else:
            action, reason = "provide_feedback", "Incorrect — explain"
        return {
            "correct": correct,
            "action": action,
            "reason": reason,
            "should_adjust_difficulty": True,
        }

    def act(
        self, decision: Dict[str, Any], student: StudentProfile
    ) -> Dict[str, Any]:
        action = decision["action"]
        if action == "generate_problem":
            return self.act_generate_problem(student)
        if action == "provide_hint":
            return self.act_provide_hint(student)
        if action == "provide_feedback":
            return self.act_provide_feedback(decision)
        return {"error": "Unknown action"}

    def act_generate_problem(
        self,
        student: StudentProfile,
        problem_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        difficulty = min(max(student.difficulty_level, 1), 5)
        if problem_id:
            prob = self.db.get_by_id(problem_id)
            if not prob:
                return {"success": False, "error": "Problem not found"}
            self.current_problem = prob
        else:
            recs = self.recommendations.recommend(
                student,
                count=5,
                sr_due=self.spaced_rep.get_due(student.name),
            )
            if recs:
                self.current_problem = random.choice(recs)
            else:
                pool = self.db.get_level(difficulty)
                self.current_problem = random.choice(pool)

        self.hint_level = 0
        self.problem_started_at = datetime.now()
        p = self.current_problem
        return {
            "success": True,
            "action": "generate_problem",
            "problem": {
                "id": p["id"],
                "question": p["question"],
                "topic": p["topic"],
                "difficulty": p["difficulty"],
                "type": p["type"],
                "estimated_time": p.get("estimated_time", 120),
            },
            "message": f"Problem loaded: {p['topic']}",
        }

    def act_provide_hint(self, student: StudentProfile) -> Dict[str, Any]:
        if not self.current_problem:
            return {"error": "No problem loaded"}
        max_hints = student.settings.get("max_hints", 3)
        self.hint_level = min(self.hint_level + 1, max_hints)
        student.hint_requests += 1
        hint_key = f"hint_{self.hint_level}"
        hint_text = self.current_problem.get(
            hint_key, "Think about the problem structure"
        )
        return {
            "success": True,
            "action": "provide_hint",
            "hint_level": self.hint_level,
            "hint": hint_text,
            "message": f"Hint {self.hint_level}/{max_hints}",
        }

    def act_provide_feedback(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        p = self.current_problem or {}
        return {
            "success": True,
            "action": "provide_feedback",
            "correct": decision.get("correct"),
            "explanation": p.get("explanation", "Review the concept"),
            "correct_answer": p.get("answer", [""])[0],
            "message": "Learn from this mistake",
        }

    def act_update_student(
        self,
        student: StudentProfile,
        correct: bool,
        time_spent: int = 0,
        hints_this_problem: int = 0,
    ) -> Dict[str, Any]:
        p = self.current_problem
        if not p:
            return {"profile_updated": False}
        topic = p["topic"]
        student.add_attempt(
            topic,
            correct,
            p["id"],
            time_spent=time_spent,
            hints_used=hints_this_problem,
            question=p.get("question", ""),
        )
        self.spaced_rep.record_attempt(p["id"], correct, student.name)
        if correct:
            student.spaced_reviews_completed += 0  # counted on review mode
        leveled_up = student.adjust_difficulty()
        new_badges = self.achievements.check_unlocks(
            student,
            {
                "correct": correct,
                "time_spent": time_spent,
                "no_hint_streak": student.no_hint_streak(),
            },
        )
        return {
            "profile_updated": True,
            "leveled_up": leveled_up,
            "new_level": student.difficulty_level,
            "new_xp": student.xp,
            "stats": student.get_stats(),
            "new_badges": new_badges,
            "time_spent": time_spent,
        }

    def get_elapsed_seconds(self) -> int:
        if not self.problem_started_at:
            return 0
        return int((datetime.now() - self.problem_started_at).total_seconds())

    def _check_answer_correctness(
        self, user_answer: str, valid_answers: List[str]
    ) -> bool:
        clean_user = (
            user_answer.strip().lower().replace(" ", "").replace("−", "-")
        )
        for valid in valid_answers:
            clean_valid = valid.lower().replace(" ", "").replace("−", "-")
            if clean_user == clean_valid:
                return True
        return False

    def run_full_cycle(
        self,
        student: StudentProfile,
        user_input: Optional[str] = None,
    ) -> Dict[str, Any]:
        observation = self.observe(student, user_input)
        decision = self.think(observation)
        action_result = self.act(decision, student)
        if user_input and observation["current_problem"]:
            time_spent = self.get_elapsed_seconds()
            update_result = self.act_update_student(
                student,
                decision.get("correct", False),
                time_spent=time_spent,
            )
            action_result.update(update_result)
        return action_result


if __name__ == "__main__":
    print("=" * 60)
    print("EGE Math Tutor v2 —", PROBLEM_DB.count(), "problems loaded")
    print("Level 1 count:", len(PROBLEMS_BY_LEVEL[1]))
    print("Badges:", len(BADGE_DEFINITIONS))
    print("=" * 60)
