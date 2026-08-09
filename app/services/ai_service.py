from groq import Groq
import json
import streamlit as st

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def get_ai_response(prompt):
    """Groq API call chestundi"""
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
    )
    return chat_completion.choices[0].message.content

def generate_technical_questions(role, experience, skills):
    """Technical questions generate chestundi"""
    prompt = f"""
    Generate 5 technical interview questions for:
    Role: {role}
    Experience: {experience}
    Skills: {skills}
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "question here", "difficulty": "easy/medium/hard"}},
            {{"question": "question here", "difficulty": "easy/medium/hard"}},
            {{"question": "question here", "difficulty": "easy/medium/hard"}},
            {{"question": "question here", "difficulty": "easy/medium/hard"}},
            {{"question": "question here", "difficulty": "easy/medium/hard"}}
        ]
    }}
    """
    return get_ai_response(prompt)

def generate_hr_questions():
    """HR questions generate chestundi"""
    import random
    seed = random.randint(1, 1000)
    prompt = f"""
    Generate 5 unique and different HR interview questions. (seed: {seed})
    Make sure questions are varied and not repetitive.
    Include questions about: teamwork, leadership, challenges, goals, strengths, weaknesses, conflict, motivation etc.
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "question here"}},
            {{"question": "question here"}},
            {{"question": "question here"}},
            {{"question": "question here"}},
            {{"question": "question here"}}
        ]
    }}
    """
    return get_ai_response(prompt)

def generate_coding_questions(role, difficulty):
    """Coding questions generate chestundi"""
    prompt = f"""
    Generate 3 {difficulty} coding questions for {role} developer.
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "question here", "difficulty": "{difficulty}"}},
            {{"question": "question here", "difficulty": "{difficulty}"}},
            {{"question": "question here", "difficulty": "{difficulty}"}}
        ]
    }}
    """
    return get_ai_response(prompt)

def evaluate_answer(question, answer, question_type):
    """Answer evaluate chestundi"""
    prompt = f"""
    Evaluate this interview answer:
    Question Type: {question_type}
    Question: {question}
    Answer: {answer}
    
    Return ONLY valid JSON, no extra text:
    {{
        "score": 8,
        "relevance": "High/Medium/Low",
        "completeness": "High/Medium/Low",
        "technical_accuracy": "High/Medium/Low",
        "communication": "High/Medium/Low",
        "feedback": "Detailed feedback here",
        "improvement": "How to improve here"
    }}
    """
    return get_ai_response(prompt)

def generate_performance_analysis(scores, questions, answers):
    """Performance analysis generate chestundi"""
    prompt = f"""
    Analyze this interview performance:
    Questions: {questions}
    Answers: {answers}
    Scores: {scores}
    
    Return ONLY valid JSON, no extra text:
    {{
        "overall_score": 75,
        "strong_areas": ["area1", "area2"],
        "weak_areas": ["area1", "area2"],
        "improvement_suggestions": ["suggestion1", "suggestion2"],
        "summary": "Overall performance summary here"
    }}
    """
    return get_ai_response(prompt)