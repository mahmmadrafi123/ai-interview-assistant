from groq import Groq
import json
import streamlit as st

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def get_ai_response(prompt):
    """Groq API call chestundi"""
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-120b",
        response_format={"type": "json_object"},
        max_completion_tokens=8192
    )

    if chat_completion.choices[0].finish_reason == "length":
        raise ValueError("AI response incomplete. Please try again.")

    return chat_completion.choices[0].message.content
    
def generate_technical_questions(role, experience, skills):
    import random
    seed = random.randint(1, 9999)
    prompt = f"""
    Generate 5 REAL industry-level technical interview questions for:
    Role: {role}
    Experience: {experience}
    Skills: {skills}
    Seed: {seed}
    
    Questions must be:
    - Asked in real companies like Google, Amazon, TCS, Infosys
    - Practical and scenario based
    - Not too simple or silly
    - Different every time
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "real question here", "difficulty": "easy/medium/hard", "answer": "detailed answer here"}},
            {{"question": "real question here", "difficulty": "easy/medium/hard", "answer": "detailed answer here"}},
            {{"question": "real question here", "difficulty": "easy/medium/hard", "answer": "detailed answer here"}},
            {{"question": "real question here", "difficulty": "easy/medium/hard", "answer": "detailed answer here"}},
            {{"question": "real question here", "difficulty": "easy/medium/hard", "answer": "detailed answer here"}}
        ]
    }}
    """
    return get_ai_response(prompt)

def generate_hr_questions():
    import random
    seed = random.randint(1, 9999)
    prompt = f"""
    Generate 5 REAL HR interview questions asked in companies. (seed: {seed})
    
    Questions must be:
    - Real HR questions asked in MNC companies
    - Varied topics: leadership, teamwork, conflict, goals, strengths
    - Different every time
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "real HR question here", "answer": "ideal answer here"}},
            {{"question": "real HR question here", "answer": "ideal answer here"}},
            {{"question": "real HR question here", "answer": "ideal answer here"}},
            {{"question": "real HR question here", "answer": "ideal answer here"}},
            {{"question": "real HR question here", "answer": "ideal answer here"}}
        ]
    }}
    """
    return get_ai_response(prompt)

def generate_coding_questions(role, difficulty):
    import random
    seed = random.randint(1, 9999)
    prompt = f"""
    Generate 3 REAL {difficulty} coding questions for {role}. (seed: {seed})
    
    Questions must be:
    - Asked in real technical interviews
    - Different every time
    - Practical coding problems
    
    Return ONLY valid JSON, no extra text:
    {{
        "questions": [
            {{"question": "coding question here", "difficulty": "{difficulty}", "answer": "solution with explanation here"}},
            {{"question": "coding question here", "difficulty": "{difficulty}", "answer": "solution with explanation here"}},
            {{"question": "coding question here", "difficulty": "{difficulty}", "answer": "solution with explanation here"}}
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
