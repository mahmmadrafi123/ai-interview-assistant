from groq import Groq
import json
import streamlit as st
import time

client = Groq(api_key=st.secrets["GROQ_API_KEY"])


def get_ai_response(prompt):
    """Groq API call with JSON validation and retry"""

    for attempt in range(3):
        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Return only valid JSON. "
                            "Keep answers concise and complete. "
                            "Do not use markdown or extra text."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="openai/gpt-oss-120b",
                response_format={"type": "json_object"},
                max_completion_tokens=8192
            )

            if chat_completion.choices[0].finish_reason == "length":
                raise ValueError("AI response incomplete.")

            result = chat_completion.choices[0].message.content

            if not result:
                raise ValueError("Empty AI response.")

            json.loads(result)

            return result

        except Exception as e:
            if attempt == 2:
                raise e

            time.sleep(2)


def generate_technical_questions(role, experience, skills):
    import random
    seed = random.randint(1, 9999)

    prompt = f"""
    Generate 5 industry-level technical interview questions.

    Role: {role}
    Experience: {experience}
    Skills: {skills}
    Seed: {seed}

    Requirements:
    - Practical and scenario-based questions
    - Different questions every time
    - Keep each answer within 50 words
    - Difficulty must be easy, medium, or hard
    - Generate exactly 5 questions

    Return ONLY valid JSON:
    {{
        "questions": [
            {{
                "question": "Technical question",
                "difficulty": "medium",
                "answer": "Short correct answer"
            }}
        ]
    }}
    """

    return get_ai_response(prompt)


def generate_hr_questions():
    import random
    seed = random.randint(1, 9999)

    prompt = f"""
    Generate 5 real HR interview questions.
    Seed: {seed}

    Requirements:
    - Leadership, teamwork, conflict, goals and strengths
    - Different questions every time
    - Keep each answer within 50 words
    - Generate exactly 5 questions

    Return ONLY valid JSON:
    {{
        "questions": [
            {{
                "question": "HR question",
                "answer": "Short ideal answer"
            }}
        ]
    }}
    """

    return get_ai_response(prompt)


def generate_coding_questions(role, difficulty):
    import random
    seed = random.randint(1, 9999)

    prompt = f"""
    Generate 3 {difficulty} coding interview questions.
    Role: {role}
    Seed: {seed}

    Requirements:
    - Practical coding problems
    - Different questions every time
    - Keep solutions concise
    - Generate exactly 3 questions

    Return ONLY valid JSON:
    {{
        "questions": [
            {{
                "question": "Coding question",
                "difficulty": "{difficulty}",
                "answer": "Short solution with explanation"
            }}
        ]
    }}
    """

    return get_ai_response(prompt)


def evaluate_answer(question, answer, question_type):
    """Evaluate interview answer"""

    prompt = f"""
    Evaluate this interview answer.

    Question Type: {question_type}
    Question: {question}
    Answer: {answer}

    Score must be between 0 and 10.
    Keep feedback concise.

    Return ONLY valid JSON:
    {{
        "score": 8,
        "relevance": "High",
        "completeness": "High",
        "technical_accuracy": "High",
        "communication": "High",
        "feedback": "Feedback here",
        "improvement": "Improvement suggestions here"
    }}
    """

    return get_ai_response(prompt)


def generate_performance_analysis(scores, questions, answers):
    """Generate performance analysis"""

    prompt = f"""
    Analyze this interview performance.

    Questions: {questions}
    Answers: {answers}
    Scores: {scores}

    Keep the analysis concise.

    Return ONLY valid JSON:
    {{
        "overall_score": 75,
        "strong_areas": ["area1", "area2"],
        "weak_areas": ["area1", "area2"],
        "improvement_suggestions": ["suggestion1", "suggestion2"],
        "summary": "Overall performance summary"
    }}
    """

    return get_ai_response(prompt)