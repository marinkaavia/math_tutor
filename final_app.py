#!/usr/bin/env python3
"""
EGE Math Tutor - Complete Web Application
Flask backend serving the AI Agent
"""

from flask import Flask, render_template, request, jsonify, session
import json
from datetime import datetime
import os

# Import the AI agent
from final_agent_core import (
    EGEMathTutorAgent,
    StudentProfile,
    PROBLEMS_DATABASE
)

app = Flask(__name__)
app.secret_key = 'ege_math_tutor_secret_key_2026'

# In-memory student storage
students = {}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_or_create_student(student_id: str) -> StudentProfile:
    """Get existing student or create new one"""
    if student_id not in students:
        students[student_id] = {
            "profile": StudentProfile(f"Student_{student_id[:8]}"),
            "agent": EGEMathTutorAgent(),
            "created_at": datetime.now().isoformat()
        }
    return students[student_id]["profile"]

def get_agent(student_id: str) -> EGEMathTutorAgent:
    """Get agent for student"""
    if student_id not in students:
        get_or_create_student(student_id)
    return students[student_id]["agent"]

# ============================================================================
# WEB ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve main application"""
    return render_template('agent.html')

@app.route('/api/student/create', methods=['POST'])
def create_student():
    """Create new student session"""
    try:
        student_id = request.json.get('student_id', f'student_{datetime.now().timestamp()}')
        student = get_or_create_student(student_id)
        
        return jsonify({
            "success": True,
            "student_id": student_id,
            "student_name": student.name,
            "stats": student.get_stats()
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/problem/generate', methods=['POST'])
def generate_problem():
    """Generate new problem"""
    try:
        student_id = request.json.get('student_id')
        student = get_or_create_student(student_id)
        agent = get_agent(student_id)
        
        # Generate problem
        result = agent.act_generate_problem(student)
        
        return jsonify({
            "success": True,
            "problem": result["problem"],
            "message": result["message"]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/answer/check', methods=['POST'])
def check_answer():
    """Check student's answer"""
    try:
        data = request.json
        student_id = data.get('student_id')
        user_answer = data.get('answer', '')
        
        student = get_or_create_student(student_id)
        agent = get_agent(student_id)
        
        if not agent.current_problem:
            return jsonify({"success": False, "error": "No problem loaded"})
        
        # Check correctness
        is_correct = agent._check_answer_correctness(
            user_answer,
            agent.current_problem["answer"]
        )
        
        # Update profile
        update_result = agent.act_update_student(student, is_correct)
        
        feedback = {
            "correct": is_correct,
            "correct_answer": agent.current_problem["answer"][0],
            "explanation": agent.current_problem["explanation"],
            "message": "✅ Correct!" if is_correct else "❌ Incorrect. Try to understand the explanation."
        }
        
        if update_result["leveled_up"]:
            feedback["level_up"] = True
            feedback["new_level"] = update_result["new_level"]
            feedback["level_up_message"] = f"🎉 Congratulations! You reached Level {update_result['new_level']}!"
        
        return jsonify({
            "success": True,
            "feedback": feedback,
            "stats": update_result["stats"]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/hint/get', methods=['POST'])
def get_hint():
    """Get hint for current problem"""
    try:
        student_id = request.json.get('student_id')
        student = get_or_create_student(student_id)
        agent = get_agent(student_id)
        
        student.hint_requests += 1
        hint_result = agent.act_provide_hint()
        
        return jsonify({
            "success": True,
            "hint": hint_result["hint"],
            "hint_level": hint_result["hint_level"],
            "message": hint_result["message"]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/stats/get', methods=['POST'])
def get_stats():
    """Get student statistics"""
    try:
        student_id = request.json.get('student_id')
        student = get_or_create_student(student_id)
        
        return jsonify({
            "success": True,
            "stats": student.get_stats()
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route('/api/session/info', methods=['GET'])
def session_info():
    """Get session information"""
    try:
        return jsonify({
            "success": True,
            "active_sessions": len(students),
            "total_problems_solved": sum(s["profile"].total_problems for s in students.values()),
            "average_accuracy": sum(s["profile"].get_stats()["accuracy"] for s in students.values()) / len(students) if students else 0
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("=" * 80)
    print("🎓 EGE MATH TUTOR - AI AGENT WEB SERVER")
    print("=" * 80)
    print("\n✨ Starting server...")
    print(f"📍 Open: http://localhost:5000")
    print(f"🤖 AI Agent: Observe-Think-Act Architecture")
    print(f"📊 Problems: {sum(len(p) for level in PROBLEMS_DATABASE.values() for p in level.values())} real EGE problems")
    print(f"⭐ Levels: 1-5 (Novice to Master)")
    print("\n" + "=" * 80 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5001)
