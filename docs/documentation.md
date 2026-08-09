# AI Interview Preparation Assistant - Project Documentation

## 1. Introduction
AI Interview Preparation Assistant is an AI-powered web application built using Python and Streamlit.
It helps job seekers prepare for technical and HR interviews through question generation, 
mock interviews, scoring, and performance analysis.

---

## 2. Problem Statement
Many job seekers struggle with:
- Lack of interview preparation resources
- No personalized feedback on answers
- Unable to practice mock interviews
- No performance tracking system

This project solves these problems using Artificial Intelligence.

---

## 3. Objectives
- Create user profiles with target role and skills
- Generate technical, HR and coding questions
- Conduct mock interview sessions
- Evaluate answers using AI
- Show performance dashboard with strong/weak areas
- Track progress across sessions

---

## 4. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core programming language |
| Streamlit | UI Framework |
| SQLite | Database |
| Groq API (LLaMA 3.3) | AI Integration |
| Git/GitHub | Version Control |

---

## 5. Architecture
User Interface (Streamlit)
↓
Service Layer
(AI Service)
↓
Repository Layer
(Database Operations)
↓
Database Layer
(SQLite)
---

## 6. Database Design

### users table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| name | TEXT | User name |
| target_role | TEXT | Target job role |
| experience_level | TEXT | Experience level |
| skills | TEXT | User skills |
| created_at | TIMESTAMP | Created time |

### sessions table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| user_id | INTEGER | Foreign Key |
| session_type | TEXT | Technical/HR |
| total_score | INTEGER | Session score |
| created_at | TIMESTAMP | Created time |

### questions table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| session_id | INTEGER | Foreign Key |
| question | TEXT | Question text |
| question_type | TEXT | Type of question |

### answers table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| question_id | INTEGER | Foreign Key |
| answer | TEXT | User answer |
| score | INTEGER | Answer score |
| feedback | TEXT | AI feedback |

---

## 7. Features

### 7.1 User Profile Creation
- Collect name, target role, experience, skills
- Store in SQLite database
- Load existing profiles

### 7.2 Technical Question Generator
- Role-based questions
- Difficulty levels shown
- Skills-based generation

### 7.3 HR Question Generator
- Random unique questions every time
- Common HR topics covered

### 7.4 Coding Question Generator
- Easy, Medium, Hard levels
- Role-based coding problems

### 7.5 Mock Interview Session
- Questions one by one
- Empty answer validation
- AI evaluation after each answer
- Score and feedback shown

### 7.6 Performance Dashboard
- Overall score display
- Strong areas identified
- Weak areas identified
- Improvement suggestions

### 7.7 Progress Tracking
- All user profiles stored
- Session history maintained

---

## 8. Testing

### Positive Test Cases
| Test | Expected Output | Result |
|------|----------------|--------|
| DB Connection | Connection object | ✅ Pass |
| Create Tables | Tables created | ✅ Pass |
| Save User | User ID returned | ✅ Pass |
| Get Users | Users list returned | ✅ Pass |

### Negative Test Cases
| Test | Expected Output | Result |
|------|----------------|--------|
| Empty Skills | Handled gracefully | ✅ Pass |
| Memory DB | Connection working | ✅ Pass |

---

## 9. Installation Guide

1. Clone repository
```bash
git clone https://github.com/mahmmadrafi123/ai-interview-assistant.git
```

2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Create `.streamlit/secrets.toml` and add: