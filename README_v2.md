# EGE Math Tutor v2.0

Professional-grade EGE mathematics tutor with Observe-Think-Act AI architecture, 50+ unique problems, gamification, and analytics.

## What's New in v2

| Area | v1 | v2 |
|------|----|----|
| Level 1 problems | 5 (with duplicates) | **16 unique** diverse problems |
| Total problems | ~17 | **53** unique |
| UI | Basic single page | Enterprise glassmorphism dashboard |
| Achievements | None | **24 badges** with unlock animations |
| Analytics | Basic stats | Charts (accuracy, topics, time, mastery) |
| Spaced repetition | None | 1→3→7→14→30 day intervals |
| Time tracking | None | Per-problem timer + stats |
| Theme | Dark only | Dark/light toggle (persisted) |
| Settings | None | Difficulty curve, hints, timer, UI scale |
| History | None | Filter, sort, retry |
| Weekly challenges | None | Rotating hard problems + bonus XP |
| Recommendations | Weak-topic only | Mastery + SR + weak areas |

## Quick Start

```bash
cd eige-agent
pip install -r requirements.txt
python final_app_v2.py
```

Open **http://localhost:5002**

v1 server (unchanged): `python final_app.py` → http://localhost:5001

## Project Files

| File | Purpose |
|------|---------|
| `final_agent_core_v2.py` | Agent, problem DB, achievements, SR, analytics |
| `final_app_v2.py` | Flask API v2 |
| `templates/index_v2.html` | Professional UI (also `index_v2.html` at root) |
| `final_agent_core.py` | Original agent (backward compatible) |
| `final_app.py` | Original Flask app |

## Problem Database

- **Level 1**: 16 problems — linear, quadratic, logs, word problems, fractions, multi-step
- **Level 2**: 12 | **Level 3**: 10 | **Level 4**: 8 | **Level 5**: 5
- Each problem includes: `id`, `question`, `answer`, `topic`, `type`, `difficulty`, `estimated_time`, `hint_1`–`hint_3`, `explanation`, `keywords`

## API Reference

All endpoints use `POST` with JSON body `{ "student_id": "..." }` unless noted.

| Endpoint | Description |
|----------|-------------|
| `/api/student/create` | Create session, return stats + settings |
| `/api/problem/generate` | Load problem (`problem_id` optional) |
| `/api/answer/check` | Check answer (`answer`, `time_spent`) |
| `/api/hint/get` | Progressive hint |
| `/api/stats/get` | Current stats |
| `/api/analytics` | Full analytics payload for charts |
| `/api/achievements` | All badges + unlock state |
| `/api/history` | Filters: `topic`, `correct_only`, `sort_by` |
| `/api/review/due` | Spaced repetition due list |
| `/api/recommendations` | Suggested problems |
| `/api/weekly-challenge` | Current week challenges |
| `/api/weekly-challenge/complete` | Mark challenge problem done |
| `/api/settings` | GET/POST user settings |
| `/api/mastery` | Per-topic mastery % |
| `/api/session/info` | GET server info |

## Architecture

```
Observe → Think → Act (unchanged core loop)
    ↓
StudentProfile (history, mastery, XP, badges)
    ↓
ProblemDatabase · AchievementSystem · SpacedRepetitionEngine
    ↓
AnalyticsCalculator · RecommendationEngine · WeeklyChallengeManager
```

## User Guide

1. **Practice** — Solve problems; timer tracks time; hints respect settings.
2. **Analytics** — View 30-day accuracy, topic performance, study time.
3. **Achievements** — Unlock badges for streaks, speed, mastery, challenges.
4. **History** — Review attempts; filter and retry any problem.
5. **Review** — Spaced repetition queue for problems due today.
6. **Challenges** — Complete weekly hard problems for +50 XP each.

## Settings

- **Theme**: dark / light (localStorage + server)
- **Difficulty curve**: normal / fast / slow (level-up thresholds)
- **Max hints**: 1–3
- **Timer**: on/off
- **UI scale**: 90–120%

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port in use | Change port in `final_app_v2.py` (`port=5002`) |
| Charts empty | Solve a few problems first |
| Module not found | Run from project root; `pip install flask` |
| v1 vs v2 | Use separate ports: 5001 (v1), 5002 (v2) |

## Success Checklist

- ✅ 15+ diverse Level 1 problems (16 delivered)
- ✅ 50+ total unique problems (53 delivered)
- ✅ 20+ badges (24 delivered)
- ✅ Professional responsive UI
- ✅ Core Observe-Think-Act preserved
- ✅ Backward compatible v1 files untouched
