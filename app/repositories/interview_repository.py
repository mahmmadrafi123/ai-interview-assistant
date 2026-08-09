import sqlite3
import json
from app.database.db_setup import create_connection

def save_user(name, target_role, experience_level, skills):
    """User profile save chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (name, target_role, experience_level, skills) VALUES (?, ?, ?, ?)",
        (name, target_role, experience_level, json.dumps(skills))
    )
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return user_id

def get_all_users():
    """Anni users fetch chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def save_session(user_id, session_type, total_score=None):
    """Interview session save chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sessions (user_id, session_type, total_score) VALUES (?, ?, ?)",
        (user_id, session_type, total_score)
    )
    conn.commit()
    session_id = cursor.lastrowid
    conn.close()
    return session_id

def save_question(session_id, question, question_type):
    """Question save chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO questions (session_id, question, question_type) VALUES (?, ?, ?)",
        (session_id, question, question_type)
    )
    conn.commit()
    question_id = cursor.lastrowid
    conn.close()
    return question_id

def save_answer(question_id, answer, score=None, feedback=None):
    """Answer save chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO answers (question_id, answer, score, feedback) VALUES (?, ?, ?, ?)",
        (question_id, answer, score, feedback)
    )
    conn.commit()
    conn.close()

def get_user_sessions(user_id):
    """User sessions fetch chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM sessions WHERE user_id=? ORDER BY created_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_session_details(session_id):
    """Session questions and answers fetch chestundi"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT q.question, q.question_type, a.answer, a.score, a.feedback
        FROM questions q
        LEFT JOIN answers a ON q.id = a.question_id
        WHERE q.session_id=?
    ''', (session_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows