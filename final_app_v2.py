#!/usr/bin/env python3
"""EGE Math Tutor v2 — Flask API with gamification and analytics."""

from datetime import datetime
from typing import Any, Dict, Tuple

from flask import Flask, jsonify, render_template, request

from final_agent_core_v2 import (
    EGEMathTutorAgent,
    PROBLEM_DB,
    StudentProfile,
    WeeklyChallengeManager,
    get_week_key,
)

app = Flask(__name__)
app.secret_key = "ege_math_tutor_v2_secret_2026"

students: Dict[str, Dict[str, Any]] = {}


def _session(student_id: str) -> Tuple[StudentProfile, EGEMathTutorAgent]:
    if student_id not in students:
        students[student_id] = {
            "profile": StudentProfile(f"Student_{student_id[:8]}"),
            "agent": EGEMathTutorAgent(),
            "created_at": datetime.now().isoformat(),
            "hints_this_problem": 0,
        }
    entry = students[student_id]
    return entry["profile"], entry["agent"]


@app.route("/")
def index() -> str:
    return render_template("index_v2.html")


@app.route("/v2")
def index_v2_alias() -> str:
    return render_template("index_v2.html")


@app.route("/api/student/create", methods=["POST"])
def create_student():
    try:
        data = request.json or {}
        student_id = data.get(
            "student_id", f"student_{datetime.now().timestamp()}"
        )
        profile, agent = _session(student_id)
        if data.get("name"):
            profile.name = data["name"]
        return jsonify({
            "success": True,
            "student_id": student_id,
            "student_name": profile.name,
            "stats": profile.get_stats(),
            "settings": profile.settings,
            "problem_count": PROBLEM_DB.count(),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/problem/generate", methods=["POST"])
def generate_problem():
    try:
        data = request.json or {}
        student_id = data["student_id"]
        profile, agent = _session(student_id)
        students[student_id]["hints_this_problem"] = 0
        problem_id = data.get("problem_id")
        result = agent.act_generate_problem(profile, problem_id=problem_id)
        return jsonify(result)
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/answer/check", methods=["POST"])
def check_answer():
    try:
        data = request.json or {}
        student_id = data["student_id"]
        user_answer = data.get("answer", "")
        time_spent = int(data.get("time_spent", 0))
        profile, agent = _session(student_id)
        entry = students[student_id]

        if not agent.current_problem:
            return jsonify({"success": False, "error": "No problem loaded"})

        if time_spent <= 0:
            time_spent = agent.get_elapsed_seconds()

        is_correct = agent._check_answer_correctness(
            user_answer, agent.current_problem["answer"]
        )
        hints_used = entry.get("hints_this_problem", 0)
        update = agent.act_update_student(
            profile, is_correct, time_spent=time_spent,
            hints_this_problem=hints_used,
        )
        entry["hints_this_problem"] = 0

        feedback = {
            "correct": is_correct,
            "correct_answer": agent.current_problem["answer"],
            "explanation": agent.current_problem["explanation"],
            "message": "Correct!" if is_correct else "Incorrect — review below.",
            "time_spent": time_spent,
        }
        if update.get("leveled_up"):
            feedback["level_up"] = True
            feedback["new_level"] = update["new_level"]
            feedback["level_up_message"] = (
                f"Level up! You reached Level {update['new_level']}!"
            )

        return jsonify({
            "success": True,
            "feedback": feedback,
            "stats": update.get("stats", profile.get_stats()),
            "new_badges": update.get("new_badges", []),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/hint/get", methods=["POST"])
def get_hint():
    try:
        student_id = request.json["student_id"]
        profile, agent = _session(student_id)
        students[student_id]["hints_this_problem"] = (
            students[student_id].get("hints_this_problem", 0) + 1
        )
        return jsonify(agent.act_provide_hint(profile))
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/stats/get", methods=["POST"])
def get_stats():
    try:
        profile, _ = _session(request.json["student_id"])
        return jsonify({"success": True, "stats": profile.get_stats()})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/analytics", methods=["POST"])
def get_analytics():
    try:
        profile, agent = _session(request.json["student_id"])
        return jsonify({
            "success": True,
            "analytics": agent.analytics.compute(profile),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/achievements", methods=["POST"])
def get_achievements():
    try:
        profile, agent = _session(request.json["student_id"])
        badges = agent.achievements.get_all_badges(profile.unlocked_badges)
        return jsonify({
            "success": True,
            "badges": badges,
            "unlocked_count": len(profile.unlocked_badges),
            "total_count": len(badges),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/history", methods=["POST"])
def get_history():
    try:
        data = request.json or {}
        profile, _ = _session(data["student_id"])
        history = profile.get_history(
            topic=data.get("topic"),
            correct_only=data.get("correct_only"),
            sort_by=data.get("sort_by", "date"),
        )
        return jsonify({"success": True, "history": history})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/review/due", methods=["POST"])
def review_due():
    try:
        profile, agent = _session(request.json["student_id"])
        due_ids = agent.spaced_rep.get_due(profile.name)
        problems = []
        for pid in due_ids:
            prob = PROBLEM_DB.get_by_id(pid)
            if prob:
                problems.append({
                    "id": prob["id"],
                    "question": prob["question"],
                    "topic": prob["topic"],
                    "difficulty": prob["difficulty"],
                })
        return jsonify({"success": True, "due": problems, "count": len(problems)})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/recommendations", methods=["POST"])
def recommendations():
    try:
        profile, agent = _session(request.json["student_id"])
        sr_due = agent.spaced_rep.get_due(profile.name)
        recs = agent.recommendations.recommend(profile, sr_due=sr_due)
        return jsonify({
            "success": True,
            "recommendations": [
                {
                    "id": r["id"],
                    "question": r["question"],
                    "topic": r["topic"],
                    "difficulty": r["difficulty"],
                    "reason": r.get("reason", ""),
                }
                for r in recs
            ],
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/weekly-challenge", methods=["POST"])
def weekly_challenge():
    try:
        profile, agent = _session(request.json["student_id"])
        week = get_week_key()
        problems = agent.weekly.get_challenge_problems()
        progress = profile.weekly_progress.get(week, [])
        return jsonify({
            "success": True,
            "week": week,
            "problems": [
                {
                    "id": p["id"],
                    "question": p["question"],
                    "difficulty": p["difficulty"],
                    "bonus_xp": 50,
                    "completed": p["id"] in progress,
                }
                for p in problems
            ],
            "time_remaining_seconds": agent.weekly.time_remaining_seconds(),
            "completed_count": len(progress),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/weekly-challenge/complete", methods=["POST"])
def complete_weekly():
    try:
        data = request.json or {}
        profile, _ = _session(data["student_id"])
        problem_id = data.get("problem_id")
        week = get_week_key()
        if week not in profile.weekly_progress:
            profile.weekly_progress[week] = []
        if problem_id and problem_id not in profile.weekly_progress[week]:
            profile.weekly_progress[week].append(problem_id)
            profile.xp += 50
        all_ids = {
            p["id"] for p in WeeklyChallengeManager(PROBLEM_DB).get_challenge_problems()
        }
        if all_ids <= set(profile.weekly_progress.get(week, [])):
            profile.weekly_challenges_completed += 1
        return jsonify({
            "success": True,
            "progress": profile.weekly_progress.get(week, []),
            "xp": profile.xp,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/settings", methods=["GET", "POST"])
def settings():
    try:
        if request.method == "GET":
            student_id = request.args.get("student_id")
        else:
            student_id = (request.json or {}).get("student_id")
        profile, _ = _session(student_id)
        if request.method == "POST":
            updates = (request.json or {}).get("settings", {})
            profile.settings.update(updates)
        return jsonify({"success": True, "settings": profile.settings})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/mastery", methods=["POST"])
def mastery():
    try:
        profile, _ = _session(request.json["student_id"])
        return jsonify({
            "success": True,
            "mastery": profile.mastery,
            "topics": sorted(profile.mastery.items(), key=lambda x: x[1]),
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.route("/api/session/info", methods=["GET"])
def session_info():
    try:
        total = sum(s["profile"].total_problems for s in students.values())
        accs = [
            s["profile"].get_stats()["accuracy"] for s in students.values()
        ]
        return jsonify({
            "success": True,
            "version": "2.0",
            "active_sessions": len(students),
            "total_problems_solved": total,
            "problem_database_size": PROBLEM_DB.count(),
            "average_accuracy": sum(accs) / len(accs) if accs else 0,
        })
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 500


@app.errorhandler(404)
def not_found(_error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(_error):
    return jsonify({"error": "Server error"}), 500


if __name__ == "__main__":
    print("=" * 60)
    print("EGE Math Tutor v2.0")
    print(f"Open: http://localhost:5002")
    print(f"Problems: {PROBLEM_DB.count()}")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5002)
